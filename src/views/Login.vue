<template>
  <div class="bg">
    <!-- ✅ 纯 CSS 背景：云端白到浅科技蓝的渐变 -->
    <div class="gradient-bg"></div>

    <!-- ✅ 网格纹理层：模拟坐标纸 -->
    <div class="grid-pattern"></div>

    <!-- ✅ 呼吸动画：浮动的光晕 -->
    <div class="breathing-glow glow-1"></div>
    <div class="breathing-glow glow-2"></div>
    <div class="breathing-glow glow-3"></div>

    <!-- ✅ 射线层：增强背景层次感 -->
    <div class="radial-rays"></div>

    <!-- ✅ 知识图谱：斜着的数学公式被圈起来 -->
    <div class="knowledge-graph">
      <!-- 左上区域 -->
      <div class="formula-node node-1">
        <div class="formula-circle">
          <span class="formula-text">∫sin(x)dx</span>
        </div>
      </div>

      <!-- 右上区域 -->
      <div class="formula-node node-2">
        <div class="formula-circle">
          <span class="formula-text">f'(x)</span>
        </div>
      </div>

      <!-- 左下区域 -->
      <div class="formula-node node-3">
        <div class="formula-circle">
          <span class="formula-text">∑(n=1)</span>
        </div>
      </div>

      <!-- 右下区域 -->
      <div class="formula-node node-4">
        <div class="formula-circle">
          <span class="formula-text">∇²f</span>
        </div>
      </div>

      <!-- 中间区域 -->
      <div class="formula-node node-5">
        <div class="formula-circle">
          <span class="formula-text">λ·v</span>
        </div>
      </div>

      <!-- 连接线 -->
      <svg class="connection-lines" viewBox="0 0 1400 900" preserveAspectRatio="none">
        <line x1="200" y1="120" x2="700" y2="450" stroke="rgba(79, 172, 254, 0.15)" stroke-width="2" />
        <line x1="1200" y1="140" x2="700" y2="450" stroke="rgba(79, 172, 254, 0.15)" stroke-width="2" />
        <line x1="180" y1="780" x2="700" y2="450" stroke="rgba(79, 172, 254, 0.15)" stroke-width="2" />
        <line x1="1220" y1="800" x2="700" y2="450" stroke="rgba(79, 172, 254, 0.15)" stroke-width="2" />
      </svg>
    </div>

    <div class="books-stage" aria-hidden="true">
      <!-- ✅ 左边数学图标：函数曲线 -->
      <div class="math-icon icon-left">
        <svg viewBox="0 0 120 120" width="120" height="120">
          <!-- 坐标轴 -->
          <line x1="20" y1="100" x2="100" y2="100" stroke="rgba(79, 172, 254, 0.8)" stroke-width="2" />
          <line x1="20" y1="100" x2="20" y2="20" stroke="rgba(79, 172, 254, 0.8)" stroke-width="2" />

          <!-- 曲线 -->
          <path d="M 25 85 Q 45 40, 65 30 T 100 50"
                stroke="rgba(79, 172, 254, 0.9)"
                stroke-width="2.5"
                fill="none"
                stroke-linecap="round" />

          <!-- 点标记 -->
          <circle cx="65" cy="30" r="3" fill="rgba(79, 172, 254, 1)" />
        </svg>
        <div class="icon-label">函数关系</div>
      </div>

      <div class="card">
        <div class="title">
          <div class="sys">考研数学知识图谱系统</div>
          <div class="sub">{{ isRegister ? '注册账号' : '登录账号' }}</div>
        </div>

        <el-form :model="form" :rules="rules" ref="formRef" label-position="top">
          <el-form-item label="账号" prop="username" required>
            <el-input v-model="form.username" placeholder="请输入账号" class="input-large" />
          </el-form-item>

          <el-form-item v-if="isRegister" label="昵称" prop="nickname">
            <el-input v-model="form.nickname" placeholder="可选：请输入昵称" class="input-large" />
          </el-form-item>

          <el-form-item label="密码" prop="password" required>
            <el-input
              v-model="form.password"
              type="password"
              show-password
              placeholder="请输入密码"
              class="input-large"
            />
          </el-form-item>

          <el-form-item v-if="isRegister" label="确认密码" prop="password2">
            <el-input
              v-model="form.password2"
              type="password"
              show-password
              placeholder="请再次输入密码"
              class="input-large"
            />
          </el-form-item>

          <div class="btn-row">
            <el-button class="btn-primary ripple" type="primary" @click="onSubmit" :loading="loading">
              {{ isRegister ? '注册' : '登录' }}
            </el-button>
          </div>

          <div class="hint">
            <span v-if="!isRegister">
              没有账号？
              <a href="javascript:;" @click="switchMode(true)">去注册</a>
            </span>
            <span v-else>
              已有账号？
              <a href="javascript:;" @click="switchMode(false)">去登录</a>
            </span>
          </div>
        </el-form>
      </div>

      <!-- ✅ 右边数学图标：微分符号 -->
      <div class="math-icon icon-right">
        <svg viewBox="0 0 120 120" width="120" height="120">
          <!-- 外圆 -->
          <circle cx="60" cy="60" r="45" stroke="rgba(79, 172, 254, 0.8)" stroke-width="2" fill="none" />

          <!-- 微分d -->
          <text x="60" y="75" font-size="48" font-weight="bold" fill="rgba(79, 172, 254, 0.9)" text-anchor="middle">d</text>

          <!-- 装饰点 -->
          <circle cx="35" cy="35" r="2.5" fill="rgba(79, 172, 254, 0.7)" />
          <circle cx="85" cy="35" r="2.5" fill="rgba(79, 172, 254, 0.7)" />
          <circle cx="85" cy="85" r="2.5" fill="rgba(79, 172, 254, 0.7)" />
        </svg>
        <div class="icon-label">微分学</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { useRouter } from "vue-router";
import { apiRegister, apiLogin } from "../api/auth";

const router = useRouter();
const formRef = ref();
const isRegister = ref(false);
const loading = ref(false);

const form = ref({
  username: "",
  password: "",
  nickname: "",
  password2: ""
});

const rules = {
  username: [{ required: true, message: "请输入账号", trigger: "blur" }],
  password: [{ required: true, message: "请输入密码", trigger: "blur" }],
  password2: [
    {
      validator: (_, val, cb) => {
        if (!isRegister.value) return cb();
        if (!val) return cb(new Error("请确认密码"));
        if (val !== form.value.password) return cb(new Error("两次密码不一致"));
        cb();
      },
      trigger: "blur"
    }
  ]
};

const switchMode = (v) => {
  isRegister.value = v;
  form.value.password = "";
  form.value.password2 = "";
};

const saveAuthToLocalStorage = (data) => {
  if (!data?.token) {
    throw new Error("后端未返回 token（请检查登录/注册接口返回值）");
  }
  localStorage.setItem("token", data.token);
  localStorage.setItem("username", data.username || "");
  localStorage.setItem("role", data.role || "user");
  if (data.id != null) localStorage.setItem("userId", String(data.id));
  if (data.nickname !== undefined) localStorage.setItem("nickname", data.nickname || "");
  if (data.avatar !== undefined) localStorage.setItem("avatar", data.avatar || "");
};

const onSubmit = async () => {
  await formRef.value.validate();
  loading.value = true;

  try {
    const payload = {
      username: form.value.username.trim(),
      password: form.value.password
    };

    if (isRegister.value) {
      payload.nickname = form.value.nickname?.trim() || null;
      const res = await apiRegister(payload);
      saveAuthToLocalStorage(res.data);
      ElMessage.success("注册成功，已自动登录");
      router.push("/app/home");
      return;
    }

    const res = await apiLogin(payload);
    saveAuthToLocalStorage(res.data);
    ElMessage.success("登录成功");
    router.push("/app/home");
  } catch (e) {
    ElMessage.error(e?.response?.data?.message || e.message || "请求失败");
  } finally {
    loading.value = false;
  }
};
</script>

<style>
/* ===================== */
/* ✅ 全局样式：删除滚动条 */
/* ===================== */
html {
  overflow: hidden !important;
  -ms-overflow-style: none !important;
  scrollbar-width: none !important;
}

body {
  overflow: hidden !important;
}

::-webkit-scrollbar {
  display: none !important;
}

::-webkit-scrollbar-track {
  display: none !important;
}

::-webkit-scrollbar-thumb {
  display: none !important;
}
</style>

<style scoped>
/* ===================== */
/* ✅ 背景：云端白到浅科技蓝的渐变 */
/* ===================== */
.bg {
  position: relative;
  min-height: 100vh;
  display: grid;
  place-items: center;
  gap: 18px;
  padding: 20px;
  overflow: hidden;
  background: linear-gradient(135deg, #fdfbfb 0%, #f5f7fb 35%, #ebedee 60%, #f0f4ff 100%);
}

/* 渐变背景：云端白 -> 浅科技蓝 */
.gradient-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #fdfbfb 0%, #f5f7fb 35%, #ebedee 60%, #f0f4ff 100%);
  z-index: 0;
}

/* ===================== */
/* ✅ 网格纹理：模拟坐标纸 */
/* ===================== */
.grid-pattern {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image:
    linear-gradient(0deg, rgba(79, 172, 254, 0.08) 1px, transparent 1px),
    linear-gradient(90deg, rgba(79, 172, 254, 0.08) 1px, transparent 1px);
  background-size: 50px 50px;
  z-index: 1;
  animation: gridFloat 25s ease-in-out infinite;
  pointer-events: none;
}

@keyframes gridFloat {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(12px);
  }
}

/* ===================== */
/* ✅ 呼吸动画：浮动的光晕 */
/* ===================== */
.breathing-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.35;
  pointer-events: none;
  z-index: 1;
  animation: breathe 8s ease-in-out infinite;
}

.glow-1 {
  width: 600px;
  height: 600px;
  top: -20%;
  left: 10%;
  background: radial-gradient(circle, rgba(79, 172, 254, 0.6), rgba(79, 172, 254, 0));
  animation-delay: 0s;
}

.glow-2 {
  width: 700px;
  height: 700px;
  bottom: -15%;
  right: 5%;
  background: radial-gradient(circle, rgba(0, 242, 254, 0.5), rgba(0, 242, 254, 0));
  animation-delay: 2s;
}

.glow-3 {
  width: 500px;
  height: 500px;
  top: 30%;
  right: 0%;
  background: radial-gradient(circle, rgba(100, 200, 254, 0.4), rgba(100, 200, 254, 0));
  animation-delay: 4s;
}

@keyframes breathe {
  0%, 100% {
    opacity: 0.2;
    transform: scale(1);
  }
  50% {
    opacity: 0.55;
    transform: scale(1.12);
  }
}

/* ===================== */
/* ✅ 射线层：增强背景层次感 */
/* ===================== */
.radial-rays {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background:
    radial-gradient(circle at 25% 75%, rgba(79, 172, 254, 0.15) 0%, transparent 50%),
    radial-gradient(circle at 75% 25%, rgba(0, 242, 254, 0.12) 0%, transparent 50%),
    radial-gradient(circle at 90% 90%, rgba(100, 200, 254, 0.1) 0%, transparent 40%);
  z-index: 2;
  pointer-events: none;
}

/* ===================== */
/* ✅ 知识图谱：斜着的数学公式被圈起来 */
/* ===================== */
.knowledge-graph {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 3;
  pointer-events: none;
}

.connection-lines {
  position: absolute;
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
}

.formula-node {
  position: absolute;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 圆圈样式 */
.formula-circle {
  width: 110px;
  height: 110px;
  border: 2.5px solid rgba(79, 172, 254, 0.35);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(15px);
  box-shadow: 0 8px 32px rgba(79, 172, 254, 0.15);
  animation: circleFloat 6s ease-in-out infinite;
}

.formula-circle::before {
  content: "";
  position: absolute;
  width: 115%;
  height: 115%;
  border: 1.5px solid rgba(79, 172, 254, 0.2);
  border-radius: 50%;
  animation: rotateBorder 8s linear infinite;
}

.formula-text {
  font-size: 17px;
  font-weight: 700;
  color: rgba(79, 172, 254, 0.85);
  text-align: center;
  position: relative;
  z-index: 1;
  font-family: 'Courier New', monospace;
}

/* 节点位置 - 4 个角 + 中心 */
.node-1 {
  top: 5%;
  left: 4%;
  animation-delay: 0s;
}

.node-2 {
  top: 6%;
  right: 3%;
  animation-delay: 0.8s;
}

.node-3 {
  bottom: 6%;
  left: 2%;
  animation-delay: 1.6s;
}

.node-4 {
  bottom: 5%;
  right: 4%;
  animation-delay: 2.4s;
}

.node-5 {
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation-delay: 3.2s;
}

@keyframes circleFloat {
  0%, 100% {
    transform: translateY(0px) scale(1);
  }
  50% {
    transform: translateY(-10px) scale(1.08);
  }
}

@keyframes rotateBorder {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* ===================== */
/* ✅ 数学图标：替代书的图片 */
/* ===================== */
.books-stage {
  position: relative;
  z-index: 10;
  width: 100%;
  max-width: 1200px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 50px;
  padding: 0 20px;
}

.math-icon {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  opacity: 0.8;
  transition: all 300ms ease;
  animation: iconFloat 3.2s ease-in-out infinite;
}

.math-icon:hover {
  opacity: 1;
  transform: scale(1.08);
}

.icon-left {
  animation-delay: 0s;
}

.icon-right {
  animation-delay: 0.35s;
}

.icon-label {
  font-size: 14px;
  font-weight: 600;
  color: rgba(79, 172, 254, 0.7);
  letter-spacing: 1px;
}

@keyframes iconFloat {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-12px);
  }
}

/* ===================== */
/* ✅ 卡片：更小更紧凑 */
/* ===================== */
.card {
  position: relative;
  z-index: 15;
  width: 100%;
  max-width: 480px;
  padding: 40px 44px 32px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid rgba(120, 100, 70, 0.15);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
  transition: transform 160ms ease, box-shadow 160ms ease;
  backdrop-filter: blur(15px);
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: 0 26px 80px rgba(0, 0, 0, 0.18);
}

/* ===================== */
/* ✅ 标题 */
/* ===================== */
.title {
  margin-bottom: 28px;
  text-align: center;
}

.sys {
  font-size: 32px;
  font-weight: 900;
  letter-spacing: 0.5px;
  color: #2f2a24;
  line-height: 1.2;
}

.sub {
  margin-top: 10px;
  font-size: 14px;
  color: #6c6359;
}

/* ===================== */
/* ✅ 表单 */
/* ===================== */
:deep(.el-form-item) {
  margin-bottom: 18px;
}

:deep(.el-form-item__label .el-form-item__required),
:deep(.el-form-item__label .el-form-item__asterisk),
:deep(.el-form-item.is-required .el-form-item__label:before) {
  display: none !important;
  content: none !important;
}

.input-large :deep(.el-input__wrapper) {
  min-height: 48px;
  padding: 0 16px;
  border-radius: 12px;
  font-size: 14px;
  transition: box-shadow 140ms ease;
}

:deep(.el-input.is-focus .el-input__wrapper),
:deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 3px rgba(59, 110, 168, 0.28) !important;
}

/* ===================== */
/* ✅ 按钮 */
/* ===================== */
.btn-row {
  display: flex;
  justify-content: center;
  margin-top: 16px;
}

.btn-primary {
  width: 100%;
  max-width: 280px;
  height: 42px;
  border-radius: 12px;
  font-weight: 800;
  letter-spacing: 1px;
  position: relative;
  overflow: hidden;
  transition: transform 120ms ease, box-shadow 120ms ease, filter 120ms ease;
  font-size: 15px;
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 28px rgba(59, 110, 168, 0.4);
  filter: saturate(1.05);
}

.btn-primary:active {
  transform: translateY(1px) scale(0.99);
  box-shadow: 0 6px 18px rgba(59, 110, 168, 0.3);
}

.ripple::after {
  content: "";
  position: absolute;
  left: 50%;
  top: 50%;
  width: 12px;
  height: 12px;
  background: rgba(255, 255, 255, 0.85);
  border-radius: 999px;
  transform: translate(-50%, -50%) scale(0);
  opacity: 0;
  pointer-events: none;
}

.ripple:active::after {
  animation: ripple-strong 560ms ease-out;
}

@keyframes ripple-strong {
  0% {
    transform: translate(-50%, -50%) scale(0);
    opacity: 0.95;
  }
  70% {
    transform: translate(-50%, -50%) scale(22);
    opacity: 0.32;
  }
  100% {
    transform: translate(-50%, -50%) scale(26);
    opacity: 0;
  }
}

/* ===================== */
/* ✅ 提示文本 */
/* ===================== */
.hint {
  margin-top: 16px;
  font-size: 13px;
  color: #6c6359;
  text-align: center;
}

.hint a {
  color: #3b6ea8;
  text-decoration: none;
  margin-left: 4px;
  font-weight: 600;
}

.hint a:hover {
  text-decoration: underline;
}

/* ===================== */
/* ✅ 响应式设计 */
/* ===================== */
@media (max-width: 1024px) {
  .books-stage {
    gap: 30px;
  }
}

@media (max-width: 768px) {
  .books-stage {
    flex-direction: column;
    gap: 20px;
  }

  .knowledge-graph {
    display: none;
  }

  .card {
    max-width: 90%;
    padding: 32px 28px 24px;
  }

  .sys {
    font-size: 26px;
  }
}

@media (max-width: 520px) {
  .card {
    max-width: 95%;
    padding: 28px 20px 20px;
  }

  .sys {
    font-size: 22px;
  }

  .btn-primary {
    max-width: 100%;
  }

  .knowledge-graph {
    display: none;
  }

  .math-icon {
    transform: scale(0.75);
  }

  .books-stage {
    gap: 10px;
  }
}
</style>