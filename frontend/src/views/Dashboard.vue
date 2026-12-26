<template>
  <div>
    <el-row :gutter="16">
      <el-col :span="4">
        <el-card shadow="hover"><div class="stat"><div class="label">机器人总数</div><div class="num">{{ s.robotTotal || 0 }}</div></div></el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover"><div class="stat"><div class="label">空闲机器人</div><div class="num green">{{ s.idleCount || 0 }}</div></div></el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover"><div class="stat"><div class="label">忙碌机器人</div><div class="num red">{{ s.busyCount || 0 }}</div></div></el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover"><div class="stat"><div class="label">任务总数</div><div class="num">{{ s.taskTotal || 0 }}</div></div></el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover"><div class="stat"><div class="label">任务完成率</div><div class="num orange">{{ s.completionRate || 0 }}%</div></div></el-card>
      </el-col>
      <el-col :span="4">
        <el-card shadow="hover"><div class="stat"><div class="label">检测结果数</div><div class="num purple">{{ s.detectionTotal || 0 }}</div></div></el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>各机器人任务统计</template>
          <el-table :data="s.robotTaskStats || []" size="small">
            <el-table-column prop="robotName" label="机器人" />
            <el-table-column prop="totalTasks" label="任务总数" width="90" />
            <el-table-column prop="completedTasks" label="完成" width="80" />
            <el-table-column label="完成率" width="150">
              <template #default="{ row }">
                <el-progress :percentage="row.totalTasks ? Math.round(row.completedTasks / row.totalTasks * 100) : 0" />
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>任务状态分布</template>
          <el-table :data="s.taskStatusStats || []" size="small">
            <el-table-column label="状态" width="120">
              <template #default="{ row }">{{ statusText(row.status) }}</template>
            </el-table-column>
            <el-table-column prop="taskCount" label="数量" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>视觉检测类别统计</template>
          <el-table :data="s.classStats || []" size="small">
            <el-table-column prop="objectClass" label="检测类别" />
            <el-table-column prop="detectCount" label="出现次数" width="100" />
            <el-table-column prop="avgConfidence" label="平均置信度" width="120" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>机器人状态概览</template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="空闲">{{ s.idleCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="忙碌">{{ s.busyCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="离线">{{ s.offlineCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="异常">{{ s.errorCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="运行中任务">{{ s.runningCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="待执行任务">{{ s.pendingCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="失败任务">{{ s.failedCount || 0 }}</el-descriptions-item>
            <el-descriptions-item label="已完成任务">{{ s.completedCount || 0 }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import api from '../api'

const s = ref({})
function statusText(x) {
  return { PENDING: '待执行', RUNNING: '运行中', COMPLETED: '已完成', FAILED: '失败', CANCELLED: '已取消' }[x] || x
}
onMounted(async () => {
  s.value = await api.get('/dashboard/summary')
})
</script>

<style scoped>
.stat { text-align: center; padding: 6px 0; }
.label { color: #909399; font-size: 13px; margin-bottom: 8px; }
.num { font-size: 28px; font-weight: 700; color: #303133; }
.num.green { color: #67c23a; }
.num.red { color: #f56c6c; }
.num.orange { color: #e6a23c; }
.num.purple { color: #7b61ff; }
.mt { margin-top: 16px; }
</style>
