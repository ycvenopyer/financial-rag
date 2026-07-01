<template>
    <el-container style="height: 95vh;width: 100%;">

        <div class="radius" style="border-radius :var(--el-border-radius-round)">
            <el-aside style="width: 100%;height: 100%;">

                <el-space direction="vertical" alignment="middle" style="width: 100%;margin-top: 10px;" wrap :size="10">
                    <el-button type="primary" size="large" @click="createNewTurn" text><el-icon
                            style="vertical-align: middle ;color:#6a005f " size="large">
                            <CirclePlus />
                        </el-icon><span style="vertical-align: middle;color:#6a005f">新建评估轮</span> </el-button>
                    <br>
                    <el-button-group v-for="turn in evalTurns" :key="turn.turn_id" style="width: 100%;height: 5vh;">

                        <el-button type="info" size="large" @click="selectTurn(turn.turn_id)"
                            :class="{ 'selected-round': turn.turn_id === currentTurnID }" style="width:80%;height: 5vh;"
                            text>
                            <el-text>评估轮{{ turn.turn_id }}</el-text>
                        </el-button>
                        <el-button type="danger" size="large" style="width:20%;height: 5vh;" text
                            @click.stop="removeTurn(turn.turn_id)"
                            :class="{ 'selected-round': turn.turn_id === currentTurnID }">
                            <el-icon>
                                <Delete />
                            </el-icon>
                        </el-button>
                    </el-button-group>

                </el-space>

            </el-aside>
        </div>

        <!-- 主体内容 -->
        <el-main style="width: 100%;height: 100%;">

            <div v-if="haveTurn">
                <div class="main-content">
                    <!-- 左侧：生成结果 -->
                    <el-card class="card">
                        <template #header>
                            <span>模型回答</span>
                        </template>
                        <div v-if="LLMResponse" style="overflow-y: auto; ">
                            <div class="optimized-result">
                                {{ LLMResponse }}
                            </div>

                            <el-button type="info" size="default" @click="copyToClipboard" class="copy-button">
                                复制
                            </el-button>

                        </div>
                        <el-empty v-else description="暂无回答内容" />



                    </el-card>

                    <!-- 右侧：指标图像 -->
                    <el-card class="card">
                        <template #header>
                            <span>指标走势</span>
                        </template>
                        <!-- 确保 chartRef 始终存在 -->
                        <div>
                            <div ref="chartRef" class="chart"></div>
                        </div>
                        <!-- 当 chartData 为空时显示提示 -->

                    </el-card>
                </div>

                <!-- 中部按钮 -->
                <div class="button-group">

                    <el-select v-model="selectedMetric" placeholder="选择评估指标" style="width: 200px;">
                        <el-option label="AnswerCorrectness" value="AnswerCorrectness" />
                        <el-option label="FactualCorrectness" value="FactualCorrectness" />
                        <el-option label="AnswerSimilarity" value="AnswerSimilarity" />
                        <el-option label="ResponseRelevancy" value="ResponseRelevancy" />
                        <el-option label="自定义指标" value="custom" />
                    </el-select>
                    <div style="width: 200px;">
                        <el-input v-if="selectedMetric === 'custom'" v-model="customMetric" placeholder="请输入自定义指标"
                            style="width: 150px; right: 10rem;">
                        </el-input>
                    </div>

                    <el-text style="margin-left: -15rem;">评估结果：
                        {{ formattedMetricData }}
                    </el-text>


                    <el-button type="success" @click="autoFillVariables" :loading="autofill_loading">
                        <el-icon size="large" right="2rem">
                            <MagicStick />
                        </el-icon>
                        自动填充变量</el-button>
                </div>
                <!-- Prompt 区域 -->
                <el-card class="prompt-card">
                    <el-row :gutter="20">
                        <!-- 左侧：Prompt 输入框 -->
                        <el-col :span="12">
                            <el-input v-model="promptInput" type="textarea" :rows="3"
                                placeholder="请输入 Prompt 模板... &#13;&#10;注意：变量请使用{ }包裹" />

                            <el-input v-model="referenceAnswer" type="textarea" :rows="3" placeholder="输入参考答案，能够提高评估准确率"
                                style="margin-top: 12px;" />
                        </el-col>

                        <!-- 右侧：参考答案输入框 -->
                        <el-col :span="12">
                            <el-input v-model="optimizeResult" type="textarea" :rows="7" placeholder="暂无优化结果" />
                        </el-col>
                    </el-row>


                    <div class="send-button-wrapper">
                        <el-button style="background-color:#6a005f" type="primary" @click="getLLMResponse" size="large"
                            :loading="llm_loading">
                            <el-icon size="large" right="2rem">
                                <Promotion />
                            </el-icon>
                            获取模型响应</el-button>

                        <el-button style="background-color:#6a005f" type="primary" @click="sendPrompt" size="large"
                            :loading="eval_loading">
                            <el-icon size="large" right="2rem">
                                <Promotion />
                            </el-icon>
                            评估并优化
                        </el-button>

                    </div>
                </el-card>
            </div>
            <el-empty v-else description="请创建或选择评估轮次" />
        </el-main>
    </el-container>
</template>

<script setup>
import { ref, onMounted, computed, markRaw, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'
import { useRoute } from 'vue-router'
import { CirclePlus, Promotion } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { API_BASE } from '@/config';
import 'element-plus/es/components/message/style/css'
import axios from 'axios'

const formattedMetricData = computed(() => formatMetricData(metricData.value));
const prompt_variables = ref([])
const optimizeResult = ref(null)
const startEval = ref(false)
const haveTurn = ref(false)
const selectedMetric = ref('')
const customMetric = ref('')
const promptInput = ref('')
const route = useRoute()
const task_id = ref(route.params.id)
const evalTurns = ref([])
const currentTurnID = ref(null)
const referenceAnswer = ref('')
const metricData = ref('尚未评估')
const LLMResponse = ref(null)

const eval_loading = ref(false)
const autofill_loading = ref(false)
const llm_loading = ref(false)

const chartRef = ref(null)
const chartInstance = ref(null)
const chartData = ref([])

const formattedChartData = (data) => {
    if (!data || data.length === 0) {
        return '暂无评估数据';
    }
    if (typeof data === 'string') {

        return data
    }

    // 提取第一个对象的值，并保留两位小数
    const value = Object.values(data[0])[0];
    return value ? parseFloat(value.toFixed(2)) : 0;
}
const formatMetricData = (data) => {
    if (!data || data.length === 0) {
        return '暂无评估数据';
    }
    if (typeof data === 'string') {

        return data
    }

    else {
        return data
            .map((item) => {
                return Object.entries(item)
                    .map(([key, value]) => `${key}: ${value.toFixed(2)}`) // 保留两位小数
                    .join(', ');
            })
            .join('; ');
    }
}
const copyToClipboard = () => {
    // 复制优化结果到剪贴板
    if (LLMResponse.value) {
        navigator.clipboard.writeText(LLMResponse.value)
            .then(() => {
                ElMessage.success('复制成功')
            })
            .catch(err => {
                console.error('复制失败:', err)
                ElMessage.error('复制失败')
            })
    } else {
        ElMessage.warning('没有可复制的内容')
    }
}

const initChart = async () => {
    if (chartRef.value) {
        chartInstance.value = markRaw(echarts.init(chartRef.value));
        window.addEventListener('resize', resizeChart);

        updateChart(); // 初始化后立即更新图表
    } else {
        console.error('chartRef is not available for initialization.');
    }
}


const updateChart = () => {

    if (!chartInstance.value) {
        console.error('Chart instance is not initialized. Skipping update.');
        return;
    }

    try {
        const option = {
            title: {
                text: '',
                left: 'center',
            },
            tooltip: {
                trigger: 'axis',
            },
            xAxis: {
                type: 'category',
                data: chartData.value.map(item => `轮次${item.turn_n}-${item.metric}`), // X轴为轮次
                name: '评估轮次',
                axisTick: {
                    alignWithLabel: true,
                },
            },
            yAxis: {
                type: 'value',
                name: '指标得分',
                min: 0,
                max: 1, // 假设指标得分范围为 0 到 1
                axisLabel: {
                    formatter: '{value}', // 格式化为小数
                },
            },
            series: [
                {
                    name: '指标数值',
                    type: 'line',
                    data: chartData.value.map(item => item.value || 0), // Y轴为指标值
                },
            ],
        };

        chartInstance.value.setOption(option);
    } catch (error) {
        console.error('更新图表失败:', error);
    }
}
const createNewTurn = async () => {

    if (eval_loading.value) {
        ElMessage.warning('正在创建评估轮次，请稍后！')
        return
    }
    // 新建评估轮次
    try {
        eval_loading.value = true
        const response = await axios.post(`${API_BASE}/prompt/tasks/${task_id.value}/evals`)
        const data = response.data
        if (data) {
            ElMessage.success('新建评估轮次成功')
            await loadTaskTurns()
        }
    }
    catch (error) {
        console.error('Error:', error)
        ElMessage.error(`新建评估轮次失败: ${error.message}`)
    }
    finally {
        eval_loading.value = false
    }

}

const get_variables = async () => {
    //获取prompt模板中被{}包裹的变量
    if (!promptInput.value) return []
    const regex = /{([^{}]+)}/g
    const matches = []
    let match
    while ((match = regex.exec(promptInput.value)) !== null) {
        matches.push(match[1])
    }

    return matches
}

const getLLMResponse = async () => {

    if (llm_loading.value) {
        ElMessage.warning('正在获取 LLM 响应，请稍后！')
        return
    }
    if (eval_loading.value || autofill_loading.value) {
        ElMessage.warning('请等待当前操作完成后再进行其他操作！')
        return
    }
    try {
        llm_loading.value = true
        if (!promptInput.value) {
            ElMessage.warning('请输入 Prompt 模板！')
            return
        }
        if ((await get_variables()).length > 0) {
            ElMessage.warning('请使用数据替换变量！推荐使用自动填充功能')
            return
        }

        const response = await axios.post(`${API_BASE}/prompt/tasks/${task_id.value}/generate-response/${currentTurnID.value}`, {
            prompt: promptInput.value,
        })
        const data = response.data
        if (data) {
            ElMessage.success('获取 LLM 响应成功')
            if (currentTurnID.value === data.turn_id) {
                LLMResponse.value = data.model_response
            }
        }
        else {
            ElMessage.error('获取 LLM 响应失败')
        }
    }
    catch (error) {
        console.error('Error:', error)
        ElMessage.error('获取 LLM 响应失败')
    }
    finally {
        llm_loading.value = false
    }
}

const autoFillVariables = async () => {
    // 客户点击自动填充变量按钮后，向后端发送请求，获取变量填充后的 Prompt

    if (autofill_loading.value) {
        ElMessage.warning('正在自动填充变量，请稍后！')
        return
    }
    if (llm_loading.value || eval_loading.value) {
        ElMessage.warning('请等待当前操作完成后再进行其他操作！')
        return
    }
    try {
        autofill_loading.value = true
        if (!promptInput.value) {
            ElMessage.warning('请输入 Prompt 模板！')
            return
        }
        prompt_variables.value = await get_variables()

        if (prompt_variables.value.length === 0) {
            ElMessage.warning('请在 Prompt 模板中使用 { } 包裹变量！')
            return
        }
        ElMessage.info('正在自动填充变量，请稍等片刻！')

        const response = await axios.post(`${API_BASE}/prompt/tasks/${task_id.value}/fill-template`, {
            prompt_template: promptInput.value,
            variables: prompt_variables.value
        })
        const data = response.data
        promptInput.value = data.filled_prompt
        ElMessage.success('变量自动填充成功')
    }
    catch (error) {
        console.error('Error:' + error)
        ElMessage.error('变量自动填充失败' + error.message)
    }
    finally {
        autofill_loading.value = false
    }
}

const removeTurn = async (turnId) => {
    // 删除评估轮次
    if (eval_loading.value) {
        ElMessage.warning('正在删除评估轮次，请稍后！')
        return
    }
    try {
        const response = await axios.delete(`${API_BASE}/prompt/tasks/${task_id.value}/evals/${turnId}`)
        ElMessage.success('删除轮次成功')
        await loadTaskTurns()
        /*if (currentTurnID.value === turnId && currentTurnID.value) {
            haveTurn.value = false
            currentTurnID.value = null
        }
            */
    }
    catch (error) {
        console.error('删除轮次失败:', error)
        ElMessage.error(`删除轮次失败: ${error.message}`)
    }
    finally {
        eval_loading.value = false
    }
}

const resizeChart = () => {
    chartInstance.value?.resize()
}


const sendPrompt = async () => {
    //客户点击评估按钮后，上传数据到后端，并获取评估结果
    console.log('当前轮次： ' + currentTurnID.value)

    if (eval_loading.value) {
        ElMessage.warning('正在评估，请稍后！')
        return
    }

    if (optimizeResult.value) {
        ElMessage.warning('本轮已评估，请新建评估轮次！')
        return
    }
    if (!promptInput.value) {
        ElMessage.warning('请输入 Prompt 模板！')
        return
    }
    if ((await get_variables()).length > 0) {
        ElMessage.warning('请使用数据替换变量！推荐使用自动填充功能')
        return
    }
    if (!selectedMetric.value) {
        ElMessage.warning('请选择评估指标！')
        return
    }
    if (selectedMetric.value === 'custom' && !customMetric.value) {
        ElMessage.warning('请输入自定义指标内容！')
        return
    }
    if (!referenceAnswer.value) {
        ElMessage.warning('请输入参考答案！')
        return
    }
    if (!LLMResponse.value) {
        ElMessage.warning('请先获取模型响应！')
        return
    }
    if (llm_loading.value || autofill_loading.value) {
        ElMessage.warning('请等待当前操作完成后再进行其他操作！')
        return
    }
    try {
        eval_loading.value = true
        ElMessage.info('正在评估，请稍等片刻！')
        startEval.value = true
        console.log(promptInput.value);
        console.log(referenceAnswer.value);
        const response = await axios.post(`${API_BASE}/prompt/tasks/${task_id.value}/evals/${currentTurnID.value}/optimize`,
            {
                prompt: promptInput.value,
                reference: referenceAnswer.value,
                metrics_used: [selectedMetric.value === 'custom' ? customMetric.value : selectedMetric.value],
            }
        )
        const data = response.data
        if (data) {
            ElMessage.success('评估成功')
            if (currentTurnID.value === data.turn_id) {
                optimizeResult.value = data.optimized_prompt
                metricData.value = data.eval_result

            }

            haveTurn.value = true

            await loadTaskTurns()
            console.log('评估结果：', metricData.value)
        }

        else {
            ElMessage.error('评估失败')
        }

    }
    catch (error) {
        console.error('Error:', error)
        ElMessage.error('prompt上传失败')
    }
    finally {
        eval_loading.value = false
    }
}


const selectTurn = async (turnId) => {
    // 选择评估轮次
    try {

        const response = await axios.get(`${API_BASE}/prompt/tasks/${task_id.value}/evals/${turnId}`)
        const data = response.data
        if (data) {
            haveTurn.value = true
            currentTurnID.value = turnId
            optimizeResult.value = data.optimized_prompt
            metricData.value = data.result
            LLMResponse.value = data.model_response
            console.log('当前轮次： ' + currentTurnID.value)
            startEval.value = true
        }
        else {
            ElMessage.error('获取评估轮次失败')
        }


    } catch (error) {
        console.error('选择轮次失败:', error)
        ElMessage.error(`获取结果失败: ${error.message}`)
    }
    finally {

    }
};

const loadTaskTurns = async () => {
    // 加载评估轮次

    try {
        eval_loading.value = true;
        const response = await axios.get(`${API_BASE}/prompt/tasks/${task_id.value}/evals`, {
            headers: {
                'Content-Type': 'application/json',
            },
        });

        if (!response.data.length) {
            evalTurns.value = [];
            eval_loading.value = false;
            haveTurn.value = false;
            chartData.value = []; // 清空图表数据
            updateChart(); // 更新图表
            return;
        }

        evalTurns.value = response.data;

        // 默认选择第一个轮次
        if (evalTurns.value.length > 0 && !currentTurnID.value) {
            haveTurn.value = true;
            await selectTurn(evalTurns.value[0].turn_id);
        } else if (evalTurns.value.length > 0 && currentTurnID.value) {
            haveTurn.value = true;
            await selectTurn(currentTurnID.value);
        } else {
            haveTurn.value = false;
        }

        chartData.value = evalTurns.value.map(turn => ({
            turn_n: turn.turn_id,
            metric: turn.metrics_names || '尚未评估', // TODO: 假设后端传入的每个轮次都有一个 metricName 字段
            value: formattedChartData(turn.result) || 0
        }));

        if (!chartInstance.value) {
            initChart(); // 初始化图表
        }

        updateChart();

    } catch (error) {
        console.error('加载失败:', error);
        ElMessage.error(`加载失败: ${error.message}`);
    } finally {
        eval_loading.value = false;
    }

}
onMounted(() => {
    loadTaskTurns()
})
onBeforeUnmount(() => {
    try {
        window.removeEventListener('resize', resizeChart)
        chartInstance.value?.dispose()
    }
    catch (error) {
        console.error("Unmount失败", error)
    }

})
</script>

<style scoped>
.main-content {
    height: 400px;
    overflow: hidden;
    display: flex;
    gap: 20px;
    margin-bottom: 20px;
}

.selected-round {
    background-color: #eed5ec !important;
    /* 背景颜色 */
    font-weight: bolder;
}

.copy-button {
    position: absolute;
    bottom: 10px;
    /* 距离底部 10px */
    right: 10px;
}


.card {
    flex: 1;

    position: relative;
    /* 设置相对定位，方便子元素绝对定位 */
    padding: 10px;
    border-radius: 4px;
    background-color: #ffffff;
    min-height: 100px;
    /* 确保卡片有一定高度 */

}

.radius {
    height: 100%;
    width: 20%;
    border: 1px solid var(--el-border-color);
    border-radius: 0px;
    margin-top: 0px;
    margin-left: 20px;
    background-color: #fff7fe;
}

.optimized-result {
    overflow-y: auto;
    white-space: pre-wrap;
    padding: 10px;
    line-height: 1.6;
    max-height: 300px;
}

.chart {
    height: 260px;
    width: 100%;
}

.button-group {
    display: flex;
    justify-content: space-between;
    margin-bottom: 20px;
}

.prompt-card {
    margin-bottom: 20px;
}

.send-button-wrapper {
    text-align: right;
    margin-top: 12px;
}
</style>
