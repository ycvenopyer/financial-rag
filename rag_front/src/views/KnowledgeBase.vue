<template>
    <el-container style="height: 100%; background: #ffffff;">

        <!-- 侧边栏数据库列表 -->
        <div class="radius" style="border-radius :var(--el-border-radius-small)">
            <el-aside style="width: 100%;">
                <el-space direction="vertical" alignment="middle" style="width: 100%;margin-top: 20px;" :size="10">
                    <div style="font-weight: bold; color: #6a005f; text-align: center; margin-bottom: 10px;">
                        数据库列表
                    </div>
                    <el-button-group v-for="db in dbList" :key="db" style="width: 100%;">
                        <el-button type="info" size="large" @click="selectDb(db)"
                            :class="{ 'selected-db': db === currentDb }"
                            style="width: 100%; text-align: left; color:#6a005f" text>
                            <el-icon style="vertical-align: middle; margin-right: 8px;">
                                <svg viewBox="0 0 1024 1024" width="1em" height="1em">
                                    <ellipse cx="512" cy="256" rx="384" ry="128" fill="#6a005f" />
                                    <path d="M128 256v384c0 70.7 171.8 128 384 128s384-57.3 384-128V256" fill="none"
                                        stroke="#6a005f" stroke-width="48" />
                                </svg>
                            </el-icon>
                            <span style="vertical-align: middle;">{{ db }}</span>
                        </el-button>
                    </el-button-group>
                </el-space>
            </el-aside>
        </div>


        <el-main>
            <div style="display: flex; flex-direction: column; align-items: center;">
                <!-- 上传文件按钮 -->
                <el-upload class="upload-demo" :action="uploadUrl" :show-file-list="false"
                    :on-success="handleUploadSuccess" :on-error="handleUploadError" :before-upload="beforeUpload"
                    :data="{ db_name: 'faiss_bge_db_' + currentDb }" style="margin-bottom: 20px;">
                    <el-button type="primary" size="large" style="color: #ffffff; background-color: #6a005f;">
                        添加文件</el-button>
                </el-upload>

                <!-- 总数显示 -->
                <div style="margin-bottom: 10px; color: #6a005f;">
                    当前知识库总文本块数：<b>{{ total }}</b>
                </div>

                <!-- 文件夹块列表 -->
                <el-row :gutter="20" style="width: 80%; margin: 0 auto;">
                    <el-col v-for="idx in Math.min(PAGE_SIZE, total - (page - 1) * PAGE_SIZE)"
                        :key="(page - 1) * PAGE_SIZE + idx" :span="4" style="margin-bottom: 20px;">
                        <div class="folder-block" @click="handleRowClick({ id: (page - 1) * PAGE_SIZE + idx })">
                            <el-icon style="font-size: 40px; color: #6a005f;">
                                <svg viewBox="0 0 1024 1024" width="1em" height="1em">
                                    <path
                                        d="M928 444.8V256c0-35.2-28.8-64-64-64H544c-17.6 0-32-14.4-32-32s14.4-32 32-32h320c70.4 0 128 57.6 128 128v188.8c0 17.6-14.4 32-32 32s-32-14.4-32-32z"
                                        fill="#6a005f" />
                                    <path
                                        d="M928 928H96c-52.8 0-96-43.2-96-96V192c0-52.8 43.2-96 96-96h320c17.6 0 32 14.4 32 32s-14.4 32-32 32H96c-17.6 0-32 14.4-32 32v640c0 17.6 14.4 32 32 32h832c17.6 0 32 14.4 32 32s-14.4 32-32 32z"
                                        fill="#6a005f" />
                                </svg>
                            </el-icon>
                            <div class="folder-id">{{ (page - 1) * PAGE_SIZE + idx }}</div>
                        </div>
                    </el-col>
                </el-row>

                <!-- 分页栏 -->
                <div style="margin-top: 20px; display: flex; align-items: center;">
                    <el-button @click="goToPage(1)" :disabled="page === 1">首页</el-button>
                    <el-button @click="goToPage(page - 1)" :disabled="page === 1">前一页</el-button>
                    <span style="margin: 0 10px;">第 {{ page }} / {{ totalPages }} 页</span>
                    <el-button @click="goToPage(page + 1)" :disabled="page === totalPages">后一页</el-button>
                    <el-button @click="goToPage(totalPages)" :disabled="page === totalPages">末页</el-button>
                    <el-input v-model.number="jumpPage" placeholder="页码" style="width: 70px; margin: 0 8px 0 48px;"
                        @keyup.enter="goToPage(jumpPage)" :min="1" :max="totalPages" type="number" />
                    <el-button @click="goToPage(jumpPage)"
                        :disabled="!jumpPage || jumpPage < 1 || jumpPage > totalPages">跳转</el-button>
                </div>
            </div>
        </el-main>

        <!-- 文件详情对话框 -->
        <el-dialog v-model="detailDialogVisible" width="50%">
            <template #title>
                源文件路径：<span style="color:#1976d2;">{{ filePath }}</span>
            </template>
            <div v-if="fileDetail">
                <pre style="white-space: pre-wrap; word-break: break-all;">{{ fileDetail }}</pre>
            </div>
            <el-empty v-else description="暂无内容" />
            <template #footer>
                <el-button @click="detailDialogVisible = false">关闭</el-button>
            </template>
        </el-dialog>
    </el-container>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElLoading, ElMessage } from 'element-plus'
import axios from 'axios'
import { API_BASE } from '@/config';

// 配置
const dbList = ['finance_book', 'eastmoney_report', 'webnews'] // 数据库列表
const currentDb = ref(dbList[0]) // 当前选中的数据库

const PAGE_SIZE = 24
const uploadUrl = `${API_BASE}/rag/visualization/add_file_to_db` // 上传接口

// 状态
let uploading = null
const filePath = ref('')
const total = ref(0)
const page = ref(1)
const totalPages = computed(() => Math.ceil(total.value / PAGE_SIZE))
const detailDialogVisible = ref(false)
const fileDetail = ref(null)
const jumpPage = ref(1)


const selectDb = async (db) => {
    currentDb.value = db
    page.value = 1
    await fetchFileList()
}
// 获取文件列表
const fetchFileList = async () => {
    const loading = ElLoading.service({
        lock: true,
        text: '正在加载，请稍候...',
        background: 'rgba(255, 255, 255, 0.7)'
    })
    try {
        const response = await axios.post(`${API_BASE}/rag/visualization/total_index_count`, {
            db_name: "faiss_bge_db_" + currentDb.value
        })
        total.value = response.data.total_index_count

    }
    catch (e) {
        ElMessage.error('获取知识库列表失败')
    }
    finally {
        loading.close()
    }
}

// 分页跳转
const goToPage = (p) => {
    if (p < 1 || p > totalPages.value) return
    page.value = p
    //fetchFileList()
}

// 上传前校验
const beforeUpload = (file) => {
    const allowedTypes = [
        'text/plain',
        'application/pdf',
        'text/html',
        'text/markdown'
    ]
    const allowedExt = ['txt', 'pdf', 'html', 'md']
    const ext = file.name.split('.').pop().toLowerCase()
    if (!allowedTypes.includes(file.type) && !allowedExt.includes(ext)) {
        ElMessage.error('仅支持txt/pdf/html/md文件')
        return false
    }
    const basename = file.name.replace(/\.[^/.]+$/, "")
    if (!/^[A-Za-z0-9]+$/.test(basename)) {
        ElMessage.error('文件名只能包含字母和数字')
        return false
    }
    uploading = ElLoading.service({
        lock: true,
        text: '正在上传文件，请稍候...',
        background: 'rgba(255, 255, 255, 0.7)'
    })
    return true
}

// 上传成功回调
const handleUploadSuccess = () => {
    if (uploading) uploading.close()
    ElMessage.success('文件上传成功')
    fetchFileList()
}

const handleUploadError = () => {
    if (uploading) uploading.close()
    ElMessage.error('文件上传失败')
}

// 查看文件详情
const handleRowClick = async (row) => {
    const loading = ElLoading.service({
        lock: true,
        text: '正在加载，请稍候...',
        background: 'rgba(255, 255, 255, 0.7)'
    })
    try {
        const response = await axios.post(`${API_BASE}/rag/visualization/document_by_index`, {
            index: (row.id - 1), // row.id是从1开始的
            db_name: "faiss_bge_db_" + currentDb.value
        })
        fileDetail.value = response.data.page_content
        filePath.value = response.data.metadata.source
        detailDialogVisible.value = true
    }
    catch (e) {
        ElMessage.error('获取文件内容失败')
    }
    finally {
        loading.close()
    }
}

// 初始化
onMounted(fetchFileList)
</script>

<style scoped>
.folder-block {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: #fff;
    border: 1px solid #e3f2fd;
    border-radius: 8px;
    padding: 24px 0 12px 0;
    cursor: pointer;
    transition: box-shadow 0.2s;
    box-shadow: 0 2px 8px rgba(25, 118, 210, 0.05);
}

.radius {
    height: 100%;
    min-width: 17.5%;
    max-width: 17.5%;
    border: 1px solid var(--el-border-color);
    border-radius: 0px;
    margin-top: 0px;
    margin-left: 0px;
    background-color: #fff7fe;
}

.selected-round {
    background-color: #6a005f !important;
    /* 背景颜色 */
    font-weight: bolder;
}

.folder-block:hover {
    box-shadow: 0 4px 16px rgba(25, 118, 210, 0.15);
    background: #ffffff;
}

.selected-db {
    background: #e3f2fd !important;
    color: #6a005f !important;
    font-weight: bold;
    border-radius: 8px;
}

.folder-id {
    margin-top: 10px;
    color: #6a005f;
    font-weight: bold;
    font-size: 1.1rem;
}

.upload-demo {
    color: #6a005f;
}
</style>