<template>
    <el-container class="RAG_main" style="height: 100%;">
        <div class="radius" style="border-radius :var(--el-border-radius-small)">

            <el-aside style="width: 100%;">

                <el-space direction="vertical" alignment="middle" style="width: 100%;margin-top: 10px;" wrap :size="10">
                    <el-button type="primary" size="large" @click="showDialogForm" text><el-icon
                            style="vertical-align: middle ;color:#6a005f " size="large">
                            <CirclePlus />
                        </el-icon><span style="vertical-align: middle;color:#6a005f ">新建对话</span> </el-button>
                    <br>
                    <el-button-group v-for="dialog in dialogs" :key="dialog.id" style="width: 100%;height: 5vh;">
                        <el-button size="large" @click="selectDialog(dialog.id)" text style=" width:80%;height: 5vh;"
                            :class="{ 'active-dialog': activeDialogId === dialog.id }">
                            <el-text>{{ dialog.name || `对话 ${dialog.id}` }}</el-text>
                        </el-button>
                        <el-button type="danger" size="large" style="width:20%;height: 5vh;" text
                            :class="{ 'active-dialog': activeDialogId === dialog.id }"
                            @click.stop="removeDialog(dialog.id)">
                            <el-icon>
                                <Delete />
                            </el-icon>
                        </el-button>
                    </el-button-group>

                </el-space>
            </el-aside>

        </div>


        <el-main>
            <div style="height: 100%;">
                <!-- 新增对话标题栏 -->
                <div class="dialog-header" v-if="activeDialog">
                    <el-text tag="b" size="large">{{ activeDialog.name || `对话 ${activeDialog.id}` }}</el-text>
                    <el-button v-if="activeDialog" @click="showEditDialogName" style="margin-left: 10px;" text>
                        <el-icon size="large" style="color:#6a005f">
                            <Edit />
                        </el-icon>
                    </el-button>
                </div>
                <div class="chat-container">
                    <!-- 消息展示区域 -->
                    <div ref="messagesContainer" class="messages-container">
                        <template v-if="currentMessages.length > 0">
                            <div v-for="(message, index) in currentMessages" :key="index" class="message-wrapper"
                                :class="message.role">
                                <div class="message" :class="message.role">
                                    <div class="message-avatar">
                                        <el-avatar v-if="message.role === 'assistant'" :size="32" :src="botAvatar" />
                                    </div>
                                    <div class="message-content">
                                        <div class="message-text">
                                            <span v-if="message.report"><a :href="message.content">报告</a>
                                            </span>
                                            <span v-else> {{ message.content }}</span>
                                            <div v-if="message.role === 'assistant' && message.sources.length"
                                                class="reference-section">
                                                <el-divider />
                                                <div class="reference-title">参考来源：</div>
                                                <el-collapse>
                                                    <el-collapse-item>
                                                        <template #title>
                                                            <span class="collapse-title">查看参考内容 ({{
                                                                message.sources.length }}条)</span>
                                                        </template>
                                                        <ul class="reference-list">
                                                            <li v-for="(source, idx) in message.sources" :key="idx">
                                                                <span class="reference-text">{{ (source)
                                                                }}</span>
                                                            </li>
                                                        </ul>
                                                    </el-collapse-item>
                                                </el-collapse>
                                            </div>
                                        </div>

                                    </div>
                                    <div class="message-avatar" v-if="message.role === 'user'">
                                        <el-avatar :size="32" :src="userAvatar" />
                                    </div>
                                </div>
                            </div>
                        </template>
                        <el-empty v-else description="请开始对话" :image-size="200" />
                    </div>
                    <!-- 新增加载状态 -->
                    <div v-if="sending" class="message-wrapper assistant">
                        <div class="message assistant">
                            <div class="message-avatar">
                                <el-avatar :size="32" :src="botAvatar" />
                            </div>
                            <div class="message-content loading-state">
                                <div class="loading-animation">
                                    <div class="dot-flashing"></div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- 输入区域 -->
                    <div class="input-container" v-if="activeDialog">
                        <el-input v-model="input" type="textarea" :rows="4" :maxlength="1000" placeholder="输入消息..."
                            show-word-limit resize="none" @keydown.enter="handleEnter" />
                        <div class="input-actions">
                            <div class="input-options">
                                <span style="margin-right: 10px; color: #6a005f;">报告生成</span>
                                <el-switch v-model="generateReport" size="large"
                                    style="margin-right: 10px; --el-switch-on-color:#6a005f;" />
                            </div>
                            <div>
                                <el-button type="primary" @click="sendMessage" :disabled="!input.trim() || sending"
                                    :loading="sending" style="background-color:#6a005f">
                                    发送
                                </el-button>
                                <el-button @click="clearInput">
                                    清空
                                </el-button>
                            </div>
                        </div>
                    </div>
                </div>

            </div>
        </el-main>
        <!-- 添加对话框 -->
        <el-dialog v-model="dialogFormVisible" title="新建对话" :close-on-click-modal="false" width="30%">

            <el-input v-model="dialogForm.name" placeholder="请输入对话名称" @keyup.enter.native.prevent="addNewDialog" />
            <template #footer>
                <span class="dialog-footer">
                    <el-button @click="dialogFormVisible = false">取消</el-button>
                    <el-button type="primary" @click="addNewDialog">
                        确认
                    </el-button>
                </span>
            </template>
        </el-dialog>
        <!-- 编辑对话名称的对话框 -->
        <el-dialog v-model="editDialogNameVisible" title="修改对话名称" width="30%">
            <el-input v-model="editDialogForm.name" @keyup.enter.native.prevent="updateDialogName" />

            <template #footer>
                <span class="dialog-footer">
                    <el-button @click="editDialogNameVisible = false">取消</el-button>
                    <el-button type="primary" @click="updateDialogName">确认</el-button>
                </span>
            </template>
        </el-dialog>
    </el-container>
</template>

<script setup>
import { CirclePlus, Delete, Edit } from '@element-plus/icons-vue';
import { ref, onMounted, computed } from 'vue';
import axios from 'axios';
import { ElMessage, ElMessageBox } from 'element-plus';
import { API_BASE } from '@/config';

// 静态资源
const userAvatar = 'https://img.icons8.com/color/96/000000/user.png';
const botAvatar = 'https://img.icons8.com/fluency/96/000000/artificial-intelligence.png';

// 对话相关数据
const dialogs = ref([]);
const activeDialogId = ref(null);
const currentMessages = ref([]);
const input = ref('');
const sending = ref(false);
const generateReport = ref(false);
// 添加对话框状态
const dialogFormVisible = ref(false);
const dialogForm = ref({
    name: ''
});
const prependLocalhost = (url) => {
    return `${url}`;
};
// 对话标题
const activeDialog = ref(null);
const editDialogNameVisible = ref(false);
const editDialogForm = ref({
    name: ''
});

const handleEnter = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault(); // 阻止默认换行行为
        sendMessage(); // 触发发送
    }
    // Shift+Enter 允许默认行为（换行）
};
// 加载所有对话
const loadDialogs = async () => {
    try {
        const response = await axios.get(`${API_BASE}/rag`);
        dialogs.value = response.data;
        if (dialogs.value.length > 0) {
            selectDialog(dialogs.value[0].id);
        }
    } catch (error) {
        ElMessage.error('加载对话失败');
        console.error('Error loading dialogs:', error);
    }
};

// 修改后的新建对话函数
const showDialogForm = () => {
    dialogForm.value.name = ''; // 清空之前的输入
    dialogFormVisible.value = true;
};

// 添加新对话
const addNewDialog = async () => {
    if (!dialogForm.value.name.trim()) {
        ElMessage.warning('请输入对话名称');
        return;
    }
    try {
        const response = await axios.post(`${API_BASE}/rag/talks`, {
            name: dialogForm.value.name
        });
        dialogs.value.push(response.data);
        selectDialog(response.data.id);

        ElMessage.success('对话创建成功');
    } catch (error) {
        ElMessage.error('创建对话失败');
        console.error('Error creating dialog:', error);
    }
    finally {
        dialogFormVisible.value = false;
    }
};

// 删除对话
const removeDialog = async (id) => {
    try {
        await ElMessageBox.confirm('确定要删除这个对话吗?', '提示', {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
        });

        await axios.delete(`${API_BASE}/rag/talks/${id}`);
        dialogs.value = dialogs.value.filter(dialog => dialog.id !== id);

        if (activeDialogId.value === id) {
            activeDialogId.value = null;
            activeDialog.value = null;
            currentMessages.value = [];
            if (dialogs.value.length > 0) {
                selectDialog(dialogs.value[0].id);
            }
        }

        ElMessage.success('对话已删除');
    } catch (error) {
        if (error !== 'cancel') {
            ElMessage.error('删除对话失败');
            console.error('Error deleting dialog:', error);
        }
    }
};

// 选择对话并加载历史消息
const selectDialog = async (id) => {
    activeDialogId.value = id;
    try {
        const response = await axios.get(`${API_BASE}/rag/talks/${id}`);
        // 查找当前对话的详细信息
        const dialog = dialogs.value.find(d => d.id === id);
        activeDialog.value = dialog;
        currentMessages.value = response.data.map(talk => {
            return [
                { role: 'user', content: talk.user, timestamp: new Date(), sources: [], report: false },
                { role: 'assistant', content: talk.report ? `http://127.0.0.1:5000${talk.answer}` : talk.answer, timestamp: new Date(), sources: talk.retrived || [], report: talk.report }
            ];
        }).flat();
        console.log(currentMessages);
    } catch (error) {
        ElMessage.error('加载对话历史失败');
        console.error('Error loading dialog history:', error);
    }
};

// 发送消息
const sendMessage = async () => {
    if (!input.value.trim() || !activeDialogId.value) { ElMessage.error('输入不得为空'); return; }

    const userMessage = {
        role: 'user',
        content: input.value,
        timestamp: new Date(),
        sources: [],
        report: false
    };

    currentMessages.value.push(userMessage);
    sending.value = true;

    try {
        let tempMessage = input.value;
        clearInput();
        if (generateReport.value) {
            const response = await axios.post(`${API_BASE}/rag/talks/${activeDialogId.value}/report`, {
                user: tempMessage
            });
            console.log(response.data);

            const botMessage = {
                role: 'assistant',
                content: `http://127.0.0.1:5000${response.data.answer}`,
                timestamp: new Date(),
                sources: response.data.retrived || [],
                report: true
            };
            currentMessages.value.push(botMessage);
        }
        else {
            const response = await axios.post(`${API_BASE}/rag/talks/${activeDialogId.value}`, {
                user: tempMessage
            });
            console.log(response.data);
            const botMessage = {
                role: 'assistant',
                content: response.data.answer,
                timestamp: new Date(),
                sources: response.data.retrived || [],
                report: false
            };

            currentMessages.value.push(botMessage);
        }


    } catch (error) {
        ElMessage.error('发送消息失败');
        console.error('Error sending message:', error);
    } finally {
        sending.value = false;
    }
};

// 清空输入
const clearInput = () => {
    input.value = '';
};

// 格式化时间
const formatTime = (date) => {
    return date.toLocaleTimeString();
};

// 新增阶段长文本方法
const truncateSource = (text) => {
    const maxLength = 50;
    return text.length > maxLength ? text.substring(0, maxLength) + ' ...' : text;
};

// 新增编辑对话名称方法
const showEditDialogName = () => {
    if (!activeDialog.value) return;
    editDialogForm.value.name = activeDialog.value.name;
    editDialogNameVisible.value = true;
};
const updateDialogName = async () => {
    if (!editDialogForm.value.name.trim()) {
        ElMessage.warning('请输入有效的对话名称');
        return;
    }

    try {
        await axios.put(`${API_BASE}/rag/talks/${activeDialog.value.id}`, {
            name: editDialogForm.value.name
        });

        // 更新前端数据
        activeDialog.value.name = editDialogForm.value.name;
        const dialogIndex = dialogs.value.findIndex(d => d.id === activeDialog.value.id);
        if (dialogIndex !== -1) {
            dialogs.value[dialogIndex].name = editDialogForm.value.name;
        }

        editDialogNameVisible.value = false;
        ElMessage.success('对话名称已更新');
    } catch (error) {
        ElMessage.error('更新对话名称失败');
        console.error('Error updating dialog name:', error);
    }
};

// 初始化加载对话
onMounted(() => {
    loadDialogs();
});
</script>

<style scoped>
.radius {
    height: 100%;
    max-width: 17.5%;
    min-width: 17.5%;
    border: 1px solid var(--el-border-color);
    border-radius: 0px;
    margin-top: 0px;
    margin-left: 0px;
    background-color: #fff7fe;

}


.text_input {
    word-break: break-all;
    word-wrap: break-word;
}

.active-dialog {
    background-color: #eed5ec !important;
    /* 背景颜色 */
    font-weight: bolder;
}

.chat-container {
    display: flex;
    flex-direction: column;
    height: 97%;
}

.messages-container {
    flex: 1;
    overflow-y: auto;
    padding: 16px;
    scroll-behavior: smooth;
}

.message-wrapper {
    width: 100%;
    display: flex;
    margin-bottom: 16px;
}

.message-wrapper.user {
    justify-content: flex-end;
}

.message-wrapper.assistant {
    justify-content: flex-start;
}

.message {
    max-width: 70%;
    display: flex;
    margin-bottom: 16px;
}

.message-avatar {
    margin-right: 12px;
    margin-left: 12px;
}

.message.user .message-text {
    background-color: #fff7fe;
    /* Light blue background for user */
    border-color: #eed5ec;
    /* Light blue border */
    border-top-right-radius: 4px;
    /* Make right corner less rounded */
}

.message.assistant .message-text {
    background-color: #f5f5f5;
    /* Light gray background for assistant */
    border-color: #e0e0e0;
    /* Light gray border */
    border-top-left-radius: 4px;
    /* Make left corner less rounded */
}

.message-text {
    padding: 12px 16px;
    border-radius: 12px;
    /* Increased border radius */
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    /* Subtle shadow */
    border: 1px solid transparent;
    /* Border will be colored differently */
    max-width: 100%;
    /* Slightly narrower for better readability */
    text-align: left;
    flex: 1;
}

.message-header {
    margin-bottom: 4px;
}

.sender-name {
    font-weight: bold;
    margin-right: 8px;
}

.message-text {
    white-space: pre-wrap;
    word-break: break-word;
}


.input-container {
    padding: 16px;
    border-top: 1px solid var(--el-border-color);
}

.input-options {
    display: flex;
    align-items: center;
    margin-right: auto;
}

.input-actions {
    display: flex;
    justify-content: flex-end;
    margin-top: 8px;
}

/* 新增加载动画样式 */
.loading-animation {
    padding: 12px 0;
    min-height: 20px;
}

.dot-flashing {
    position: relative;
    width: 10px;
    height: 10px;
    border-radius: 5px;
    background-color: #999;
    color: #999;
    animation: dotFlashing 1s infinite linear alternate;
    animation-delay: 0.5s;
    margin-left: 15px;
}

.dot-flashing::before,
.dot-flashing::after {
    content: '';
    display: inline-block;
    position: absolute;
    top: 0;
    width: 10px;
    height: 10px;
    border-radius: 5px;
    background-color: #999;
    color: #999;
}

.dot-flashing::before {
    left: -15px;
    animation: dotFlashing 1s infinite alternate;
    animation-delay: 0s;
}

.dot-flashing::after {
    left: 15px;
    animation: dotFlashing 1s infinite alternate;
    animation-delay: 1s;
}

@keyframes dotFlashing {
    0% {
        background-color: #999;
    }

    50%,
    100% {
        background-color: #e0e0e0;
    }
}

/* 调整加载状态样式 */
.loading-state {
    min-height: 60px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

/* 新增对话标题样式 */
.dialog-header {
    margin: auto;
    border-bottom: 1px solid var(--el-border-color);
    display: flex;
    align-items: center;
    background-color: var(--el-bg-color);
    position: sticky;
    top: 0;
    z-index: 10;
}

/* 新增参考来源样式 */
.reference-section {
    margin-top: 8px;
    font-size: 0.9em;
}

.reference-title {
    color: var(--el-text-color-secondary);
    margin-bottom: 8px;
    font-weight: bold;
}

.reference-list {
    padding-left: 20px;
    margin: 0;
}

.reference-list li {

    margin-bottom: 4px;
}

.reference-text {
    font-size: 0.9em;
}

.collapse-title {
    font-size: 0.85em;
    color: var(--el-color-primary);
}

/* 调整折叠面板样式 */
:deep(.el-collapse) {

    --el-collapse-border-color: transparent;

}

:deep(.el-collapse-item__header) {
    background-color: #f5f5f5;
    padding: 0;
    height: auto;
    line-height: 1.5;

}

:deep(.el-collapse-item__content) {
    background-color: #f5f5f5;
    padding: 0;
    padding-top: 8px;
}
</style>