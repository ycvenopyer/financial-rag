<template>
  <div class="main" style="height: 95vh;">
    <el-container style="height: 100%;">
      <el-header class="header">
        <el-tabs class="demo-tabs" @tab-change="tabClick">
          <el-tab-pane label="RAG应用" name="RAG">
          </el-tab-pane>
          <el-tab-pane label="知识库管理" name="KnowledgeBase">
          </el-tab-pane>
          <el-tab-pane label="RAG评估平台" name="RAG eval">
          </el-tab-pane>
          <el-tab-pane label="Prompt模板评估平台" name="Prompt eval">
          </el-tab-pane>
        </el-tabs>
      </el-header>
      <div v-if="tabOn == 'RAG'" style="height: 95%;">
        <RAG />
      </div>
      <div v-if="tabOn == 'KnowledgeBase'" style="height: 95%;">
        <KnowledgeBase />
      </div>

      <div v-if="tabOn == 'RAG eval'" style="height: 95%;">
        <RAGEval />
      </div>
      <div v-if="tabOn == 'Prompt eval'" style="height: 95%;">
        <PromptEval />
      </div>

    </el-container>



  </div>
</template>

<script>



import RAG from './RAG.vue';
import RAGEval from './RAG_eval.vue';
import PromptEval from './Prompt_eval.vue';
import KnowledgeBase from './KnowledgeBase.vue';

export default {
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
    },
    tabClick(tab) {
      this.tabOn = tab;
    }
  },

  components: { RAG, RAGEval, PromptEval, KnowledgeBase },

  name: 'HelloWorld',
  props: {
    msg: String
  },
  data() {
    return {
      input: '',
      output: '',
      tabOn: 'RAG',
    }
  }
}
</script>

<script setup>

</script>
<!-- Add "scoped" attribute to limit CSS to this component only -->
<style scoped>
.radius {
  height: 100%;
  width: 20%;
  border: 1px solid var(--el-border-color);
  border-radius: 0px;
  margin-top: 0px;
}


.header {
  background: #6a005f;
  padding: 0;
  height: 7vh;
  display: flex;
  align-items: center;
}

.demo-tabs {
  width: 100%;
  padding: 0 20px;
}

:deep(.el-tabs__header) {
  margin: 0;
}

:deep(.el-tabs__nav-wrap::after) {
  background-color: transparent;
}

:deep(.el-tabs__item) {
  color: #fff7fe;
  font-weight: 500;
  padding: 0px 0px 0px 0px;
  margin-right: 20px;
  height: 60px;
  line-height: 60px;
  transition: all 0.3s;
}



:deep(.el-tabs__item:hover) {
  color: #fff7fe;
  background-color: rgba(255, 255, 255, 0.1);
}

:deep(.el-tabs__item.is-active) {
  color: #fff7fe;
  background-color: rgba(255, 255, 255, 0.2);
}

:deep(.el-tabs__active-bar) {
  background-color: #fff7fe;
  height: 3px;
}

:deep(.el-tabs__nav) {
  margin-left: 20px;
}

/* 调整内容区域样式 */
</style>