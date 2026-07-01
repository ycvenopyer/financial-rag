<template>
    <div class="task-list-container">

        <!-- 操作区 -->
        <div class="header">
            <div class="intro-section">
                <h2 v-if="props.taskType === 'rag'" class="intro-title">RAG评估任务</h2>
                <h2 v-else class="intro-title">Prompt评估任务</h2>
                <p v-if="props.taskType === 'rag'" class="intro-text">
                    RAG评估任务用于测试和优化检索增强生成系统的性能。
                    您可以创建评估任务来分析模型在知识检索、回答准确性等方面的表现。
                </p>
                <p v-else class="intro-text">
                    Prompt评估任务用于测试不同提示模板对模型输出的影响。
                    通过创建评估任务，您可以比较不同Prompt的效果，优化提示工程策略。
                </p>
            </div>
            <div class="button-container">
                <el-button type="primary" size="large" @click="dialogVisible = true"
                    style="background-color:#6a005f">新建任务</el-button>
            </div>
        </div>

        <!-- 卡片列表 -->
        <div class="task-grid">
            <TaskCard v-if="props.taskType === 'rag'" v-for="task in ragTasks" :taskType="props.taskType"
                :key="task.task_id" :task="task" @edit="editTask" @delete="deleteTask" />
            <TaskCard v-if="props.taskType === 'prompt'" v-for="task in promptTasks" :taskType="props.taskType"
                :key="task.task_id" :task="task" @edit="editTask" @delete="deleteTask" />
        </div>

        <!-- 新建任务弹窗 -->
        <el-dialog v-model="dialogVisible" title="新建任务" :close-on-click-modal="false" width="400px">
            <el-input v-model="newTaskTitle" placeholder="请输入任务名称" />
            <template #footer>
                <el-button @click="dialogVisible = false">取消</el-button>
                <el-button type="primary" @click="createTask" :loading="creatingTask">创建</el-button>
            </template>
        </el-dialog>
    </div>
</template>

<script setup>
import TaskCard from '@/components/TaskCard.vue'
import { API_BASE } from '@/config';
import { ElMessage } from 'element-plus'
import { ref, computed, onMounted, getCurrentInstance, onActivated } from 'vue'


// 定义 props
const props = defineProps({
    taskType: {
        type: String,
        required: true, // 必须传递 'prompt' 或 'rag'
        validator: (value) => ['prompt', 'rag'].includes(value)
    },
})



// 其他逻辑
const dialogVisible = ref(false)
const newTaskTitle = ref('')
// API基础路径
const ragTasks = ref([])
const promptTasks = ref([])
const creatingTask = ref(false)
const loadingTasks = ref(false)
const { proxy } = getCurrentInstance()

/* const getCurrentTimeString = () => {
    const now = new Date()
    const pad = (n) => (n < 10 ? '0' + n : n)
    return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())} ` +
        `${pad(now.getHours())}:${pad(now.getMinutes())}:${pad(now.getSeconds())}`
}
        */
// 获取任务列表
const fetchTasks = async () => {
    try {
        loadingTasks.value = true
        if (props.taskType === 'rag') {
            const response = await proxy.$http.get(`${API_BASE}/ragas`, {
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            if (!response.data) {
                ragTasks.value = []
                loadingTasks.value = false
                return
            }
            ragTasks.value = response.data
        } else if (props.taskType === 'prompt') {
            const response = await proxy.$http.get(`${API_BASE}/prompt`, {
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            if (!response.data) {
                promptTasks.value = []
                loadingTasks.value = false
                return
            }
            promptTasks.value = response.data

        }
        else {
            console.error('Invalid taskType:', props.taskType)
        }

    } catch (error) {
        console.error('获取任务列表失败:', error)
    } finally {

        loadingTasks.value = false
    }
}
const createTask = async () => {
    if (!newTaskTitle.value.trim()) return

    if (creatingTask.value) {
        ElMessage.warning('正在创建任务，请稍后...')
        return
    }

    try {
        creatingTask.value = true
        if (props.taskType === 'rag') {

            const response = await proxy.$http.post(`${API_BASE}/ragas/tasks`, {
                name: newTaskTitle.value
            }, {
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            ragTasks.value.unshift(response.data)
        } else if (props.taskType === 'prompt') {
            const response = await proxy.$http.post(`${API_BASE}/prompt/tasks`, {
                name: newTaskTitle.value
            }, {
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            promptTasks.value.unshift(response.data)
        } else {
            console.error('Invalid taskType:', props.taskType)
        }
        dialogVisible.value = false
        newTaskTitle.value = ''
    } catch (error) {
        console.error('创建任务失败:', error)
    } finally {
        creatingTask.value = false
    }
}

const deleteTask = async (id) => {
    console.log(id)
    try {
        if (props.taskType === 'rag') {
            await proxy.$http.delete(`${API_BASE}/ragas/tasks/${id}`, {
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            ragTasks.value = ragTasks.value.filter(task => task.task_id !== id)
        } else if (props.taskType === 'prompt') {
            await proxy.$http.delete(`${API_BASE}/prompt/tasks/${id}`, {
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            promptTasks.value = promptTasks.value.filter(task => task.task_id !== id)
        } else {
            console.error('Invalid taskType:', props.taskType)
        }

        ElMessage.success('删除任务成功')

    } catch (error) {
        console.error('删除任务失败:', error)

    }

}

onMounted(fetchTasks)
</script>

<style scoped>
.task-list-container {
    min-height: 90vh;
    padding: 1rem 0 0;
    margin: 0;
    background-color: #ffffff;
    color: #fff;
    box-sizing: border-box;
    position: relative;
}

/* 顶部标题栏样式 */
.header {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: start;
    margin-bottom: 1rem;
    margin-left: 3rem;
}

.intro-section {
    min-width: 100%;
    max-width: 100%;
    margin-bottom: 1rem;
    text-align: left;
}

.intro-title {
    color: #6a005f;
    margin-bottom: 0.5rem;
    margin-top: 0.5rem;
    font-size: 1.5rem;
    text-align: left;

}

.intro-text {
    color: #666;
    line-height: 1.6;
    margin: 0;
    text-align: left;

}

.button-container {
    width: 100%;
    display: flex;
    justify-content: flex-start;
    margin-bottom: 1rem;
}

/* 操作按钮区域 */
.task-actions {
    padding: 1.5rem 2rem 0;
    position: sticky;
    /* 固定按钮 */
    top: 0;
    background-color: #ffffff;
    z-index: 0;
}

/* 卡片展示区 */
.task-grid {
    padding: 2rem 2rem 2rem;
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 1rem;
}
</style>