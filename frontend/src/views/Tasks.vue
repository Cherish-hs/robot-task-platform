<template>
  <el-card shadow="never">
    <div class="toolbar">
      <el-input v-model="filter.keyword" placeholder="任务名称" clearable style="width: 150px" @keyup.enter="search" />
      <el-select v-model="filter.robotId" placeholder="全部机器人" clearable style="width: 150px" @change="search">
        <el-option v-for="r in robots" :key="r.id" :label="r.name" :value="r.id" />
      </el-select>
      <el-select v-model="filter.experimentId" placeholder="全部实验" clearable style="width: 170px" @change="search">
        <el-option v-for="e in experiments" :key="e.id" :label="e.name" :value="e.id" />
      </el-select>
      <el-select v-model="filter.taskType" placeholder="全部类型" clearable style="width: 130px" @change="search">
        <el-option label="导航" value="NAVIGATION" />
        <el-option label="巡检" value="INSPECTION" />
        <el-option label="视觉" value="VISION" />
        <el-option label="其他" value="OTHER" />
      </el-select>
      <el-select v-model="filter.status" placeholder="全部状态" clearable style="width: 130px" @change="search">
        <el-option v-for="(v, k) in statusMap" :key="k" :label="v" :value="k" />
      </el-select>
      <el-button type="primary" icon="Search" @click="search">查询</el-button>
      <el-button type="success" icon="Plus" @click="openAdd">新建任务</el-button>
    </div>

    <el-table :data="list" border stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="任务名称" min-width="140" />
      <el-table-column label="类型" width="80">
        <template #default="{ row }">{{ typeText(row.taskType) }}</template>
      </el-table-column>
      <el-table-column prop="robotName" label="机器人" width="100" />
      <el-table-column prop="experimentName" label="实验" min-width="130" />
      <el-table-column label="目标点" width="120">
        <template #default="{ row }">({{ row.targetX }}, {{ row.targetY }})</template>
      </el-table-column>
      <el-table-column label="状态" width="95">
        <template #default="{ row }">
          <el-tag :type="statusTag(row.status)">{{ statusMap[row.status] || row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="priority" label="优先级" width="70" />
      <el-table-column prop="creatorName" label="创建人" width="100" />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button text type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination class="pager" background layout="total, prev, pager, next" :total="total"
      :page-size="size" v-model:current-page="page" @current-change="load" />

    <el-dialog v-model="dialog.visible" :title="dialog.id ? '编辑任务' : '新建任务'" width="520px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="任务名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="任务类型" prop="taskType">
          <el-select v-model="form.taskType" style="width: 100%">
            <el-option label="导航 NAVIGATION" value="NAVIGATION" />
            <el-option label="巡检 INSPECTION" value="INSPECTION" />
            <el-option label="视觉 VISION" value="VISION" />
            <el-option label="其他 OTHER" value="OTHER" />
          </el-select>
        </el-form-item>
        <el-form-item label="执行机器人" prop="robotId">
          <el-select v-model="form.robotId" style="width: 100%">
            <el-option v-for="r in robots" :key="r.id" :label="`${r.name} (${r.model})`" :value="r.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="所属实验" prop="experimentId">
          <el-select v-model="form.experimentId" style="width: 100%">
            <el-option v-for="e in experiments" :key="e.id" :label="e.name" :value="e.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标 X"><el-input-number v-model="form.targetX" :precision="3" :step="0.5" /></el-form-item>
        <el-form-item label="目标 Y"><el-input-number v-model="form.targetY" :precision="3" :step="0.5" /></el-form-item>
        <el-form-item label="优先级" prop="priority">
          <el-select v-model="form.priority" style="width: 100%">
            <el-option label="高" :value="1" />
            <el-option label="中" :value="2" />
            <el-option label="低" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="dialog.id" label="状态">
          <el-select v-model="form.status" style="width: 100%">
            <el-option v-for="(v, k) in statusMap" :key="k" :label="v" :value="k" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog.visible = false">取消</el-button>
        <el-button type="primary" @click="submit">确定</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'

const list = ref([])
const robots = ref([])
const experiments = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const formRef = ref()
const statusMap = { PENDING: '待执行', RUNNING: '运行中', COMPLETED: '已完成', FAILED: '失败', CANCELLED: '已取消' }
const filter = reactive({ keyword: '', robotId: null, experimentId: null, taskType: '', status: '' })
const dialog = reactive({ visible: false, id: null })
const form = reactive({ name: '', taskType: 'NAVIGATION', robotId: null, experimentId: null, targetX: 0, targetY: 0, status: 'PENDING', priority: 2, remark: '' })
const rules = {
  name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  taskType: [{ required: true, message: '请选择任务类型', trigger: 'change' }],
  robotId: [{ required: true, message: '请选择执行机器人', trigger: 'change' }],
  experimentId: [{ required: true, message: '请选择所属实验', trigger: 'change' }]
}

function typeText(t) { return { NAVIGATION: '导航', INSPECTION: '巡检', VISION: '视觉', OTHER: '其他' }[t] || t }
function statusTag(s) { return { PENDING: 'info', RUNNING: 'warning', COMPLETED: 'success', FAILED: 'danger', CANCELLED: 'info' }[s] || 'info' }

async function load() {
  const res = await api.get('/tasks', { params: { ...filter, page: page.value, size: size.value } })
  list.value = res.list
  total.value = res.total
}
function search() { page.value = 1; load() }
function openAdd() {
  dialog.id = null
  Object.assign(form, { name: '', taskType: 'NAVIGATION', robotId: robots.value[0]?.id || null, experimentId: experiments.value[0]?.id || null, targetX: 0, targetY: 0, status: 'PENDING', priority: 2, remark: '' })
  dialog.visible = true
}
function openEdit(row) {
  dialog.id = row.id
  Object.assign(form, {
    name: row.name, taskType: row.taskType, robotId: row.robotId, experimentId: row.experimentId,
    targetX: row.targetX != null ? Number(row.targetX) : 0, targetY: row.targetY != null ? Number(row.targetY) : 0,
    status: row.status, priority: row.priority, remark: row.remark || ''
  })
  dialog.visible = true
}
async function submit() {
  await formRef.value.validate()
  if (dialog.id) {
    await api.put(`/tasks/${dialog.id}`, form)
    ElMessage.success('修改成功')
  } else {
    await api.post('/tasks', form)
    ElMessage.success('新建成功')
  }
  dialog.visible = false
  load()
}
async function remove(row) {
  await ElMessageBox.confirm(`确定删除任务 ${row.name} 吗？`, '提示', { type: 'warning' })
  await api.delete(`/tasks/${row.id}`)
  ElMessage.success('删除成功')
  load()
}
onMounted(async () => {
  robots.value = await api.get('/robots')
  experiments.value = await api.get('/experiments')
  await load()
})
</script>

<style scoped>
.toolbar { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }
.pager { margin-top: 16px; justify-content: flex-end; }
</style>
