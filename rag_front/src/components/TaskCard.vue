<template>
    <el-card class="task-card" shadow="hover">
        <h3>{{ task.name }}</h3>
        <!-- <p style="font-size: 1rem; color: #aaa;">创建时间：{{ task.createdAt }}</p> -->
        <div style="margin-top: 10px;">
            <el-button size="default" type="primary" style="background-color:#6a005f"
                @click="navigateToTask">进入</el-button>
            <el-button size="default" type="danger" @click="$emit('delete', task.task_id)">删除</el-button>
        </div>
    </el-card>
</template>

<script setup>
import { defineProps } from 'vue'
import { useRouter } from 'vue-router'

const props = defineProps({
    task: Object,
    taskType: String // 新增 taskType 属性
})

const router = useRouter()

const navigateToTask = () => {
    router.push(`/${props.taskType}-eval/${props.task.task_id}`)
}
</script>

<style scoped>
.task-card {
    background-color: #ffffff;
    color: #000000;
}
</style>