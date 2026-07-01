<template>
    <el-container style="height: 100%;width: 100%;">
        <TaskList taskType="prompt" />

    </el-container>
</template>

<script>
export default {
    components: {
        TaskList: () => import('../components/TaskList.vue')
    },
    methods: {
        textOutput() {
            if (this.input.trim()) {
                this.output = this.input;
                this.input = ''
                alert(this.output);
            }
        },
        click() {
            alert("CLICKED");
        }
    },

    name: 'PromptEval',
    data() {
        return {
            input: '',
            output: ''
        }
    }
}
</script>

<!-- Add "scoped" attribute to limit CSS to this component only -->
<style scoped>
:deep().el-upload .el-upload-dragger {
    width: 90%;
    height: 50vh;
    margin: auto;
}

.radius {
    width: 90%;
    height: 50vh;
    border: 1px solid var(--el-border-color);
    border-radius: 0px;
    margin: auto;

}

:deep().el-image {
    border: 1px solid var(--el-border-color);
    border-radius: 0px;
    width: 100%;
    height: 90%;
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
</style>