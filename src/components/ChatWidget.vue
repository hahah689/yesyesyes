<template>
  <div class="chat-widget">
    <!-- Chat Panel -->
    <transition name="slide">
      <div v-if="open" class="chat-panel">
        <div class="chat-header">
          <span>💬 智能客服小智</span>
          <el-button :icon="Close" circle size="small" @click="open=false" />
        </div>
        <div class="chat-body" ref="chatBody">
          <div class="welcome-msg">
            <p>👋 您好！我是智能客服小智。</p>
            <p>您可以咨询以下问题：</p>
            <div class="quick-btns">
              <el-button v-for="q in quickQuestions" :key="q" size="small" @click="sendQuick(q)">{{ q }}</el-button>
            </div>
          </div>
          <div v-for="(msg, i) in messages" :key="i" :class="['msg', msg.role]">
            <div class="msg-content">{{ msg.content }}</div>
          </div>
          <div v-if="loading" class="msg bot"><div class="msg-content typing">小智正在思考...</div></div>
        </div>
        <div class="chat-input">
          <el-input v-model="input" placeholder="请输入问题..." @keyup.enter="send" size="small">
            <template #append><el-button :icon="Promotion" @click="send" /></template>
          </el-input>
        </div>
      </div>
    </transition>

    <!-- Floating Button -->
    <div class="chat-bubble" @click="toggleChat">
      <span v-if="!open">💬</span>
      <span v-else style="font-size:18px;line-height:1">✕</span>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch } from 'vue';
import { Close, Promotion } from '@element-plus/icons-vue';
import apiClient from '@/utils/api';

const open = ref(false);
const input = ref('');
const messages = ref([]);
const loading = ref(false);
const chatBody = ref(null);

const quickQuestions = ['退货流程', '物流查询', '如何使用优惠券', '会员权益'];

function toggleChat() {
  open.value = !open.value;
}

function sendQuick(q) {
  input.value = q;
  send();
}

async function send() {
  const text = input.value.trim();
  if (!text) return;
  messages.value.push({ role: 'user', content: text });
  input.value = '';
  loading.value = true;
  await scrollDown();

  try {
    const res = await apiClient.get('/coupons/chat', { params: { q: text } });
    messages.value.push({ role: 'bot', content: res.answer });
  } catch {
    messages.value.push({ role: 'bot', content: '抱歉，客服系统暂不可用，请稍后再试。人工客服时间：9:00-21:00。' });
  } finally {
    loading.value = false;
    await scrollDown();
  }
}

async function scrollDown() {
  await nextTick();
  if (chatBody.value) {
    chatBody.value.scrollTop = chatBody.value.scrollHeight;
  }
}

watch(open, async (val) => {
  if (val) await scrollDown();
});
</script>

<style scoped>
.chat-widget { position: fixed; bottom: 24px; right: 24px; z-index: 9999; font-family: system-ui, sans-serif; }
.chat-bubble { width: 56px; height: 56px; border-radius: 50%; background: linear-gradient(135deg, #ff6b6b, #ff8e53); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 26px; cursor: pointer; box-shadow: 0 4px 16px rgba(255,107,107,0.4); transition: transform 0.2s; }
.chat-bubble:hover { transform: scale(1.1); }
.chat-panel { position: absolute; bottom: 68px; right: 0; width: 340px; height: 440px; background: #fff; border-radius: 12px; box-shadow: 0 8px 32px rgba(0,0,0,0.15); display: flex; flex-direction: column; overflow: hidden; }
.chat-header { padding: 12px 16px; background: linear-gradient(135deg, #ff6b6b, #ff8e53); color: #fff; font-weight: bold; display: flex; justify-content: space-between; align-items: center; font-size: 15px; }
.chat-body { flex: 1; overflow-y: auto; padding: 12px; display: flex; flex-direction: column; gap: 10px; }
.welcome-msg { text-align: center; color: #666; font-size: 13px; line-height: 1.8; }
.quick-btns { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin-top: 10px; }
.msg { display: flex; max-width: 85%; }
.msg.user { align-self: flex-end; }
.msg.bot { align-self: flex-start; }
.msg-content { padding: 8px 12px; border-radius: 12px; font-size: 13px; line-height: 1.6; word-break: break-word; }
.msg.user .msg-content { background: #ff6b6b; color: #fff; border-bottom-right-radius: 4px; }
.msg.bot .msg-content { background: #f0f0f0; color: #333; border-bottom-left-radius: 4px; }
.typing { color: #999; font-style: italic; }
.chat-input { padding: 10px 12px; border-top: 1px solid #eee; background: #fafafa; }
.slide-enter-active, .slide-leave-active { transition: all 0.3s ease; }
.slide-enter-from, .slide-leave-to { opacity: 0; transform: translateY(20px) scale(0.95); }
@media (max-width: 480px) { .chat-panel { width: calc(100vw - 32px); right: -8px; height: 60vh; } .chat-widget { right: 12px; bottom: 12px; } }
</style>
