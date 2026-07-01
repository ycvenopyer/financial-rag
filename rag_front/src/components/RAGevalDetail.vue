<template>
    <el-container style="height: 95vh;width: 100%;">
        <div class="radius" style="border-radius :var(--el-border-radius-round)">

            <el-aside style="width: 100%;height: 100%;">

                <el-space direction="vertical" alignment="middle" style="width: 100%;margin-top: 10px;" wrap :size="10">
                    <el-button type="primary" size="large" @click="showUploadDialog" text><el-icon
                            style="vertical-align: middle ;color:#6a005f " size="large">
                            <CirclePlus />
                        </el-icon><span style="vertical-align: middle;color: #6a005f;">新建评估轮</span>
                    </el-button>
                    <br>
                    <el-button-group v-for="turn in evalTurns" :key="turn.turn_id" style="width: 100%;height: 5vh;">
                        <el-button
                            :class="{ 'selected-round': turn.turn_id === (currentTurn == null ? -1 : currentTurn.id) }"
                            type="info" size="large" @click="selectTurn(turn.turn_id)" style="width:80%;height: 5vh;"
                            text>
                            <el-text>评估轮{{ turn.turn_id }}</el-text>
                        </el-button>
                        <el-button type="danger" size="large" style="width:20%;height: 5vh;" text
                            @click.stop="removeTurn(turn.turn_id)"
                            :class="{ 'selected-round': turn.turn_id === (currentTurn == null ? -1 : currentTurn.id) }">
                            <el-icon>
                                <Delete />
                            </el-icon>
                        </el-button>
                    </el-button-group>

                </el-space>



            </el-aside>
        </div>
        <el-main>
            <el-row style="width: 100%; height: 100%;">
                <el-col :span="24" v-if="currentTurn">
                    <div class="result-container">
                        <!-- 指标卡片 -->
                        <div class="metrics">
                            <el-card v-for="(value, key) in currentTurn.metrics" :key="key" shadow="hover"
                                class="metric-card">
                                <template #header>
                                    <div class="metric-header">{{ formatMetricName(key) }}</div>
                                </template>
                                <div class="metric-value">
                                    <el-progress v-if="typeof value === 'number'" type="dashboard"
                                        :percentage="(value * 100).toFixed(1)" :color="getProgressColor(value)" />
                                    <div class="metric-score">{{ (value * 100).toFixed(1) }}%</div>
                                </div>
                            </el-card>
                        </div>

                        <!-- 详细结果表格 -->
                        <div class="result-content">
                            <el-card shadow="hover" style="height: 100%;">
                                <template #header>
                                    <div class="result-header">
                                        <span>详细评估结果 (轮次 {{ currentTurn.id }})</span>
                                        <el-button type="primary" size="small" @click="refreshResults"
                                            :loading="loading">
                                            刷新结果
                                        </el-button>
                                    </div>
                                </template>
                                <div v-if="currentTurn.results && currentTurn.results.length > 0">
                                    <el-table :data="currentTurn.results" border style="width: 100%"
                                        v-loading="loading">
                                        <el-table-column v-for="col in resultColumns" :key="col.prop" :prop="col.prop"
                                            :label="col.label" :formatter="formatColumnValue" />
                                    </el-table>
                                </div>
                                <el-empty v-else description="暂无评估数据" />
                            </el-card>
                        </div>
                        <div class="result-chart">
                            <el-card shadow="hover" style="margin-bottom: 20px;">
                                <template #header>
                                    <div class="chart-header">评估指标趋势分析</div>
                                </template>
                                <div id="chartLine" ref="chartContainer" style="width:100%;height: 300px;margin: auto;">

                                </div>
                            </el-card>
                        </div>
                    </div>
                </el-col>

                <el-col :span="24" v-else>
                    <el-empty description="请选择/新建评估轮次" />
                </el-col>
            </el-row>
        </el-main>
    </el-container>
    <!-- 文件上传对话框 -->
    <el-dialog v-model="uploadDialogVisible" title="上传评估文件" width="50%" :close-on-click-modal="false">
        <el-upload ref="upload" class="upload-demo" drag action="uploadUrl" :limit="1" :on-exceed="handleExceed"
            :auto-upload="false" :on-change="handleFileChange" :file-list="fileList" :disabled="loading">
            <el-icon style="height: 90%;" class="el-icon--upload">
                <UploadFilled />
            </el-icon>
            <div class="el-upload__text">
                <b style="font-size: large;">拖拽文件到此处或<em>点击上传</em></b>
            </div>
            <template #tip>
                <div class="el-upload__tip">仅支持 excel/csv 文件，每次限传1个文件</div>
            </template>
        </el-upload>

        <template #footer>
            <el-button @click="uploadDialogVisible = false" :disabled="loading">取消</el-button>
            <el-button type="primary" @click="submitUpload" :loading="loading" :disabled="!selectedFile">
                确认上传并创建
            </el-button>
        </template>
    </el-dialog>
</template>

<script>
export default {
    name: 'RAG_eval',
}
</script>
<script setup>
import { CirclePlus, UploadFilled } from '@element-plus/icons-vue';
import { ref, onMounted, computed, getCurrentInstance, nextTick } from 'vue';
import { genFileId } from 'element-plus';
import { useRoute } from 'vue-router';
import * as echarts from 'echarts';

import { markRaw } from 'vue';
import { API_BASE } from '@/config';
import { onBeforeUnmount } from 'vue';
const upload = ref();
const evalTurns = ref([]);
const uploadUrl = computed(() => `${API_BASE}/ragas/tasks/${task_id.value}/evals`)
const currentTurn = ref(null);
const uploadDialogVisible = ref(false);
const loading = ref(false);
const selectedFile = ref(null);
const fileList = ref([]);
const resultColumns = computed(() => {
    if (!currentTurn.value?.results || currentTurn.value.results.length === 0) return []

    const metricColumns = [
        { prop: 'context_recall', label: '上下文召回率', width: 120 },
        { prop: 'faithfulness', label: '忠实度', width: 120 },
        { prop: 'factual_correctness', label: '事实准确性', width: 120 }
    ]

    return [...metricColumns]
})
// 获取路由参数
const route = useRoute()
const task_id = ref(route.params.id)
const { proxy } = getCurrentInstance()

// 图表相关
const chart = ref(null)
const chartContainer = ref(null)

// 初始化图表
const initChart = async () => {
    if (chart.value) {
        return;
    }
    // 确保容器存在且图表未初始化
    if (!chartContainer.value) {
        setTimeout(initChart, 100);
        return;
    }

    try {
        chart.value = markRaw(echarts.init(document.getElementById('chartLine')));
        window.addEventListener('resize', resizeChart);
        // 初始化后立即尝试渲染一次
        renderChart();
    } catch (error) {
        console.error('图表初始化失败:', error);
    }
}

// 调整图表大小
const resizeChart = () => {
    chart.value?.resize()
}

// 渲染图表数据
const renderChart = () => {
    // 确保图表实例存在
    if (!chart.value) {
        initChart(); // 尝试初始化图表
        if (!chart.value) return; // 如果初始化后仍然不存在则返回
    }
    // 确保有评估轮数据
    if (!evalTurns.value || !evalTurns.value.length) {
        // 清空图表显示"暂无数据"提示
        chart.value?.setOption({
            title: {
                text: '暂无评估数据',
                left: 'center',
                top: 'center'
            }
        });
        return;
    }

    try {
        const turnNumbers = evalTurns.value.map(t => t.turn_id);
        const seriesData = [
            {
                name: '上下文召回率',
                type: 'line',
                data: evalTurns.value.map(turn => {
                    const values = turn.result.map(r => r?.context_recall || 0);
                    return (values.reduce((sum, val) => sum + val, 0) / values.length) * 100;
                }),
                smooth: true
            },
            {
                name: '忠实度',
                type: 'line',
                data: evalTurns.value.map(turn => {
                    const values = turn.result.map(r => r?.faithfulness || 0);
                    return (values.reduce((sum, val) => sum + val, 0) / values.length) * 100;
                }),
                smooth: true
            },
            {
                name: '事实准确性',
                type: 'line',
                data: evalTurns.value.map(turn => {
                    const values = turn.result.map(r => r?.['factual_correctness(mode=f1)'] || 0);
                    return (values.reduce((sum, val) => sum + val, 0) / values.length) * 100;
                }),
                smooth: true
            }
        ];
        // 清除之前可能存在的错误配置
        chart.value.clear();
        const option = {
            legend: {
                data: ['上下文召回率', '忠实度', '事实准确性'],
                bottom: 0,
                selected: {
                    '上下文召回率': true,
                    '忠实度': true,
                    '事实准确性': true
                },

            },
            xAxis: {
                type: 'category',
                data: turnNumbers,
                name: '评估轮次',
                axisTick: {
                    alignWithLabel: true
                },
            },
            yAxis: {
                type: 'value',
                min: 0,
                max: 100,
                axisLabel: {
                    formatter: '{value}%'
                },
                name: '指标得分'

            },
            series: seriesData
        };
        chart.value.setOption(option);
    } catch (error) {
        console.error('图表渲染失败:', error);
    }
}


const handleExceed = (files) => {
    upload.value.clearFiles()
    const file = files[0]
    file.uid = genFileId()
    upload.value.handleStart(file)
};
const handleFileChange = (file) => {
    selectedFile.value = file;
};
const selectTurn = async (turnId) => {
    try {
        loading.value = true
        const response = await proxy.$http.get(`${API_BASE}/ragas/tasks/${task_id.value}/evals/${turnId}`)


        const data = response.data

        currentTurn.value = {
            id: turnId,
            turn_n: data.turn_n,
            metrics: parseMetrics(data.result),
            results: formatResults(data.result)
        }
        console.log(currentTurn.value);
    } catch (error) {
        console.error('选择轮次失败:', error)
        ElMessage.error(`获取结果失败: ${error.message}`)
    } finally {
        loading.value = false
    }
};


const formatColumnValue = (row, column) => {
    const value = row[column.property]
    if (typeof value === 'number') {
        return value.toFixed(4)
    }
    return value || '-'
}

const getProgressColor = (value) => {
    const score = value * 100
    if (score >= 80) return '#67C23A'
    if (score >= 60) return '#E6A23C'
    return '#F56C6C'
}
// 评估结果格式化
const parseMetrics = (result) => {
    if (!result) return {}
    var f_context_recall = 0;
    var f_faithfulness = 0;
    var f_factual_correctness = 0;
    for (const res in result) {
        console.log(res)
        f_context_recall += result[res].context_recall || 0;
        f_faithfulness += result[res].faithfulness || 0;
        f_factual_correctness += result[res]['factual_correctness(mode=f1)'] || 0;
    }
    f_context_recall /= result.length;
    f_faithfulness /= result.length;
    f_factual_correctness /= result.length;
    return {
        context_recall: f_context_recall || 0,
        faithfulness: f_faithfulness || 0,
        factual_correctness: f_factual_correctness || 0
    }
}
const formatMetricName = (name) => {
    const names = {
        'context_recall': '上下文召回率',
        'faithfulness': '忠实度',
        'factual_correctness': '事实准确性'
    }
    return names[name] || name
}
const formatResults = (result) => {
    if (!result || !result.length) { return [] }

    return result.map(item => ({
        context_recall: item.context_recall,
        faithfulness: item.faithfulness,
        factual_correctness: item['factual_correctness(mode=f1)']
    }))
}
// 数据加载
const loadTaskTurns = async () => {
    try {
        loading.value = true

        const response = await proxy.$http.get(`${API_BASE}/ragas/tasks/${task_id.value}/evals`,
            {
                headers: {
                    'Content-Type': 'application/json'
                }
            }
        )
        if (!response.data.length) {
            evalTurns.value = []
            loading.value = false
            return
        }


        evalTurns.value = response.data
        console.log(evalTurns.value)

        if (!chart.value) {
            initChart();
        }
        // 渲染图表
        renderChart()
        // 默认选择第一个轮次
        if (evalTurns.value.length > 0) {
            await selectTurn(evalTurns.value[0].turn_id)
        }
    } catch (error) {
        console.error('加载失败:', error)
        ElMessage.error(`加载失败: ${error.message}`)
    } finally {
        loading.value = false
    }
}

const showUploadDialog = () => {
    fileList.value = [];
    selectedFile.value = null;
    uploadDialogVisible.value = true;

};
const removeTurn = async (turnId) => {
    try {
        const response = await proxy.$http.delete(
            `${API_BASE}/ragas/tasks/${task_id.value}/evals/${turnId}`
        )

        ElMessage.success('评估轮已删除')

        // 重新加载列表
        await loadTaskTurns()
        if (currentTurn.value?.id === turnId) {
            currentTurn.value = null
        }
    } catch (error) {
        console.error('删除失败:', error)
        ElMessage.error(`删除失败: ${error.message}`)
    }

};
const submitUpload = async () => {
    try {
        loading.value = true
        const formData = new FormData()
        formData.append('file', selectedFile.value.raw)

        const response = await proxy.$http.post(
            uploadUrl.value,
            formData,
            {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            }
        );
        const data = response.data
        ElMessage.success(`评估轮 ${data.turn_id} 创建成功`)
        const results = await proxy.$http.get(
            `${API_BASE}/ragas/tasks/${task_id.value}/evals/${data.turn_id}/`
        )
        const res = results.data
        // 重新加载轮次列表
        await loadTaskTurns()
        selectTurn(data.turn_id)
        uploadDialogVisible.value = false
    } catch (error) {
        console.error('上传失败:', error)
        ElMessage.error(`上传失败: ${error.message}`)
    } finally {
        loading.value = false
    }
};
const refreshResults = async () => {
    try {
        loading.value = true
        if (!currentTurn.value) return

        // 触发后端重新评估
        const evalResponse = await proxy.$http.get(
            `${API_BASE}/ragas/tasks/${task_id.value}/evals/${currentTurn.value.id}`
        )
        const res = evalResponse.data
        // 重新加载结果
        await selectTurn(currentTurn.value.id)
        ElMessage.success('评估结果已刷新')
    } catch (error) {
        console.error('刷新失败:', error)
        ElMessage.error(`刷新失败: ${error.message}`)
    } finally {
        loading.value = false
    }
}
onMounted(() => {
    loadTaskTurns();

});

onBeforeUnmount(() => {
    try {
        window.removeEventListener('resize', resizeChart)
        chart.value?.dispose()
    }
    catch (error) {
        console.error("Unmount失败", error)
    }

})
</script>
<!-- Add "scoped" attribute to limit CSS to this component only -->
<style scoped>
:deep().el-upload .el-upload-dragger {
    width: 90%;
    height: 50vh;
    margin: auto;
}

.radiusRES {
    width: 90%;
    height: 50vh;
    border: 1px solid var(--el-border-color);
    border-radius: 0px;
    margin: auto;


}

.radius {
    height: 100%;
    width: 17.5%;
    border: 1px solid var(--el-border-color);
    border-radius: 0px;
    margin-top: 0px;
    margin-left: 20px;
    background-color: #fff7fe;
}

:deep().el-image {
    border: 1px solid var(--el-border-color);
    border-radius: 0px;
    width: 100%;
    height: 100%;
}

.radius .image-slot {
    margin: auto;
    justify-content: center;
    align-items: center;
    width: 100%;
    height: 100%;
    background: var(--el-fill-color-light);
    color: var(--el-text-color-secondary);
    font-size: 30px;
}

.radius .image-slot .el-icon {
    font-size: 30px;
}

.arrow {
    vertical-align: middle;
    margin-top: 25vh;

}

.result {
    height: 10%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.metric-value {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
}

.metric-score {
    font-size: 16px;
    font-weight: bold;
}

.chart-header {
    font-weight: bold;
    font-size: 16px;
}

.result-chart {
    margin-top: 20px;
}

/* 确保图表容器有正确的高度 */
:deep()#chart-container {
    width: 100%;
    height: 300px;
}

.selected-round {
    background-color: #eed5ec !important;
    /* 背景颜色 */
    font-weight: bolder;
}
</style>