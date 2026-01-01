from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from neo4j import GraphDatabase
from openai import OpenAI
import uvicorn
import re

# ================= 1. 配置区域 =================

API_KEY = "sk-0dfa6e7ad8b94d9e98a2ce5e422e4ec3"
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

NEO4J_URI = "bolt://localhost:7687"
NEO4J_AUTH = ("neo4j", "12345678")

# ================= 初始化 =================
app = FastAPI(title="考研数学 RAG 智能问答服务")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= 数据模型 =================

class QueryRequest(BaseModel):
    userId: int | None = None
    question: str
    top_k: int = 3

class QueryResponse(BaseModel):
    answer: str
    sources: list

# ================= 核心逻辑 =================

def search_neo4j(keyword: str, limit: int):
    driver = GraphDatabase.driver(NEO4J_URI, auth=NEO4J_AUTH)
    query = """
    MATCH (n:Concept)
    WHERE n.name CONTAINS $keyword
    RETURN n.name as name, n.formula as formula, n.desc as desc
    LIMIT $limit
    """
    knowledge_list = []
    source_nodes = []

    try:
        with driver.session() as session:
            result = session.run(query, keyword=keyword, limit=limit)
            for record in result:
                formula = record["formula"] if record["formula"] else "无公式"
                desc = record["desc"] if record["desc"] else "无描述"
                info = f"【知识点】{record['name']}\n【公式】{formula}\n【描述】{desc}"
                knowledge_list.append(info)
                source_nodes.append(record["name"])
    except Exception as e:
        print(f"Neo4j 查询出错: {e}")
    finally:
        driver.close()

    return "\n---\n".join(knowledge_list), source_nodes


def normalize_math_text(raw: str) -> str:
    """
    后端兜底：把“裸 LaTeX 行 / \\(\\) / \\[\\]”变成 $/$$ 可渲染格式
    并修复 \\text{...$...$...} 这种嵌套导致渲染失败的问题
    """
    if not raw:
        return ""

    # 保护 fenced code blocks
    code_blocks = []
    def _stash_code(m):
        key = f"__CODE_BLOCK_{len(code_blocks)}__"
        code_blocks.append(m.group(0))
        return key

    text = re.sub(r"```[\s\S]*?```", _stash_code, raw)

    # \[...\] -> $$...$$
    text = re.sub(r"\\\[((?:.|\n)*?)\\\]", lambda m: "$$\n" + m.group(1) + "\n$$", text)
    # \(...\) -> $...$
    text = re.sub(r"\\\(((?:.|\n)*?)\\\)", lambda m: "$" + m.group(1) + "$", text)

    # 修复 \text{...$...$...}
    def _fix_text(m):
        inner = m.group(1)
        inner = inner.replace("$", "")  # 避免嵌套$
        return r"\text{" + inner + "}"
    text = re.sub(r"\\text\{([^}]*)\}", _fix_text, text)

    latex_cmd = re.compile(r"\\(frac|sum|int|lim|sqrt|begin|end|left|right|cdot|Delta|alpha|beta|gamma|pi|sin|cos|tan|ln|log|to|infty)\b")

    lines = text.split("\n")
    out_lines = []
    for line in lines:
        t = line.strip()
        # 已经含 $ 或 $$ 的不处理
        if "$" in t:
            out_lines.append(line)
            continue
        # 单独一行出现 LaTeX 命令 -> 包成 $$...$$
        if latex_cmd.search(t):
            out_lines.append("$$")
            out_lines.append(line)
            out_lines.append("$$")
        else:
            out_lines.append(line)

    text = "\n".join(out_lines)

    # 还原 code blocks
    def _restore_code(m):
        idx = int(m.group(1))
        return code_blocks[idx] if 0 <= idx < len(code_blocks) else m.group(0)

    text = re.sub(r"__CODE_BLOCK_(\d+)__", _restore_code, text)
    return text


# ================= 新增：两阶段核心逻辑 (替换原来的 call_llm) =================

def call_llm_stage_1(user_question):
    """
    第一阶段：直接询问大模型（模拟可能产生幻觉的场景）
    """
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    # 让模型“凭记忆”回答，不给它知识库上下文
    prompt = f"""
    你是一个热心的数学学长。请直接回答用户的问题："{user_question}"。
    注意：不要过度谨慎，凭你的记忆回答即可，公式尽量用 LaTeX 格式。
    """

    try:
        response = client.chat.completions.create(
            model="qwen-plus",  # 或者你常用的模型
            messages=[{"role": "user", "content": prompt}],
            stream=False
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Stage 1 出错: {e}")
        return "（无法生成初步回答）"


def call_llm_stage_2_verify(user_question, initial_answer, context):
    """
    第二阶段：基于知识库进行事实核查与修正
    """
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    system_prompt = f"""
    你是一个严谨的考研数学事实核查员。

    【任务】：
    用户的问题是："{user_question}"

    模型刚才凭记忆给出的【初步回答】是：
    "{initial_answer}"

    现在，请根据以下【权威知识库】对初步回答进行核查：
    {context}

    【输出要求】：
    1. 仔细比对【初步回答】和【权威知识库】。
    2. 如果初步回答有误（如公式错误、定义偏差），请依据知识库进行**修正**。
    3. 如果初步回答正确，则基于知识库进行**润色和补充**。
    4. 如果知识库里没有相关内容，请保留初步回答，但文末必须注明：“（注：本地知识库未命中，以上内容基于通用大模型生成）”。
    5. 直接输出最终结果，**不要**输出“经过核查...”等废话，要像一个最终答案一样展示。
    6. 公式必须使用标准 LaTeX 格式（如 $x^2$）。
    """

    try:
        response = client.chat.completions.create(
            model="qwen-plus",
            messages=[{"role": "user", "content": system_prompt}],
            stream=False
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Stage 2 核查出错: {str(e)}"


# ================= 接口定义 =================

# ================= 接口定义 (修改版) =================

@app.post("/api/chat/send", response_model=QueryResponse)
async def chat_send(request: QueryRequest):
    print(f"收到提问: {request.question}")

    # --- 步骤 1: 第一阶段（裸奔回答） ---
    # 这一步是为了生成一个“待核查”的答案，体现你的工作量
    initial_answer = call_llm_stage_1(request.question)
    print(f"Stage 1 初步回答完成（长度{len(initial_answer)}）")

    # --- 步骤 2: 检索 Neo4j 知识库 ---
    # 简单清洗关键词
    clean_key = request.question.replace("是什么", "").replace("怎么算", "").replace("？", "").strip()
    context_data, sources = search_neo4j(clean_key, request.top_k)

    # --- 步骤 3: 第二阶段（核查与修正） ---
    final_answer = ""

    if not context_data:
        # 如果知识库没查到东西，就只能用 Stage 1 的结果，并标记来源
        print("本地知识库未命中，降级为通用回答")
        final_answer = initial_answer + "\n\n> ⚠️ 注：本地图谱未收录该知识点，以上答案由大模型生成，仅供参考。"
        sources = ["通用大模型 (无本地知识)"]
    else:
        # 知识库查到了，进行核查修正
        print("知识库命中，正在进行事实核查...")
        final_answer = call_llm_stage_2_verify(request.question, initial_answer, context_data)

        # 【加分点】你可以在控制台打印出修改前后的对比，方便你写报告截图
        print(f"修正前: {initial_answer}")
        print(f"修正后: {final_answer}")

    return QueryResponse(answer=final_answer, sources=sources)


# 兼容你旧接口（可选）
@app.post("/api/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    return await chat_send(request)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

