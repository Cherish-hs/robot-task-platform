<template>
  <el-card shadow="never">
    <div class="toolbar">
      <el-select v-model="filter.taskId" placeholder="全部任务" clearable style="width: 200px" @change="search">
        <el-option v-for="t in tasks" :key="t.id" :label="t.name" :value="t.id" />
      </el-select>
      <el-select v-model="filter.result" placeholder="全部结果" clearable style="width: 140px" @change="search">
        <el-option label="成功" value="SUCCESS" />
        <el-option label="失败" value="FAILED" />
        <el-option label="部分成功" value="PARTIAL" />
      </el-select>
      <el-button type="primary" icon="Search" @click="search">查询</el-button>
      <el-button type="success" icon="Plus" @click="openAdd">录入执行记录</el-button>
    </div>

    <el-table :data="list" border stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="taskName" label="任务名称" min-width="150" />
      <el-table-column prop="robotName" label="机器人" width="100" />
      <el-table-column prop="startTime" label="开始时间" min-width="165" />
      <el-table-column prop="endTime" label="结束时间" min-width="165" />
      <el-table-column prop="durationSeconds" label="耗时(秒)" width="90" />
      <el-table-column label="结果" width="95">
        <template #default="{ row }">
          <el-tag :type="resultTag(row.result)">{{ resultMap[row.result] || row.result }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="message" label="说明" min-width="170" show-overflow-tooltip />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button text type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination class="pager" background layout="total, prev, pager, next" :total="total"
      :page-size="size" v-model:current-page="page" @current-change="load" />

    <el-dialog v-model="dialog.visible" :title="dialog.id ? '编辑执行记录' : '录入执行记录'" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="所属任务" prop="taskId">
          <el-select v-model="form.taskId" :disabled="!!dialog.id" style="width: 100%">
            <el-option v-for="t in tasks" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始时间" prop="startTime">
          <el-date-picker v-model="form.startTime" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="结束时间" prop="endTime">
          <el-date-picker v-model="form.endTime" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="执行结果" prop="result">
          <el-select v-model="form.result" style="width: 100%">
            <el-option label="成功" value="SUCCESS" />
            <el-option label="失败" value="FAILED" />
            <el-option label="部分成功" value="PARTIAL" />
          </el-select>
        </el-form-item>
        <el-form-item label="说明"><el-input v-model="form.message" type="textarea" /></el-form-item>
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
const tasks = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const formRef = ref()
const resultMap = { SUCCESS: '成功', FAILED: '失败', PARTIAL: '部分成功' }
const filter = reactive({ taskId: null, result: '' })
const dialog = reactive({ visible: false, id: null })
const form = reactive({ taskId: null, startTime: '', endTime: '', result: 'SUCCESS', message: '' })
const rules = {
  taskId: [{ required: true, message: '请选择任务', trigger: 'change' }],
  startTime: [{ required: true, message: '请选择开始时间', trigger: 'change' }],
  endTime: [{ required: true, message: '请选择结束时间', trigger: 'change' }],
  result: [{ required: true, message: '请选择执行结果', trigger: 'change' }]
}
function resultTag(r) { return { SUCCESS: 'success', FAILED: 'danger', PARTIAL: 'warning' }[r] || 'info' }

async function load() {
  const res = await api.get('/records', { params: { ...filter, page: page.value, size: size.value } })
  list.value = res.list
  total.value = res.total
}
function search() { page.value = 1; load() }
function openAdd() {
  dialog.id = null
  Object.assign(form, { taskId: tasks.value[0]?.id || null, startTime: '', endTime: '', result: 'SUCCESS', message: '' })
  dialog.visible = true
}
function openEdit(row) {
  dialog.id = row.id
  Object.assign(form, { taskId: row.taskId, startTime: row.startTime, endTime: row.endTime, result: row.result, message: row.message || '' })
  dialog.visible = true
}
async function submit() {
  await formRef.value.validate()
  if (dialog.id) {
    await api.put(`/records/${dialog.id}`, form)
    ElMessage.success('修改成功')
  } else {
    await api.post('/records', form)
    ElMessage.success('录入成功（任务状态已同步更新）')
  }
  dialog.visible = false
  load()
}
async function remove(row) {
  await ElMessageBox.confirm('确定删除该执行记录吗？', '提示', { type: 'warning' })
  await api.delete(`/records/${row.id}`)
  ElMessage.success('删除成功')
  load()
}
onMounted(async () => {
  const r = await api.get('/tasks', { params: { page: 1, size: 100 } })
  tasks.value = r.list
  await load()
})
</script>

<style scoped>
.toolbar { display: flex; gap: 12px; margin-bottom: 14px; }
.pager { margin-top: 16px; justify-content: flex-end; }
</style>
