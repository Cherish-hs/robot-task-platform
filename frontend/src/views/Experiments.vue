<template>
  <el-card shadow="never">
    <div class="toolbar">
      <el-input v-model="filter.keyword" placeholder="实验名称" clearable style="width: 170px" @keyup.enter="load" />
      <el-select v-model="filter.status" placeholder="全部状态" clearable style="width: 140px" @change="load">
        <el-option v-for="(v, k) in statusMap" :key="k" :label="v" :value="k" />
      </el-select>
      <el-button type="primary" icon="Search" @click="load">查询</el-button>
      <el-button type="success" icon="Plus" @click="openAdd">新增实验</el-button>
    </div>

    <el-table :data="list" border stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="实验名称" min-width="150" />
      <el-table-column prop="type" label="类型" width="120" />
      <el-table-column prop="ownerName" label="负责人" width="110" />
      <el-table-column prop="startDate" label="开始" width="110" />
      <el-table-column prop="endDate" label="结束" width="110" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusTag(row.status)">{{ statusMap[row.status] || row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="描述" min-width="160" show-overflow-tooltip />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button text type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog.visible" :title="dialog.id ? '编辑实验' : '新增实验'" width="520px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="实验名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="form.type" style="width: 100%">
            <el-option label="导航 NAVIGATION" value="NAVIGATION" />
            <el-option label="视觉 VISION" value="VISION" />
            <el-option label="巡检 INSPECTION" value="INSPECTION" />
            <el-option label="其他 OTHER" value="OTHER" />
          </el-select>
        </el-form-item>
        <el-form-item label="负责人" prop="ownerId">
          <el-select v-model="form.ownerId" placeholder="请选择负责人" style="width: 100%">
            <el-option v-for="u in users" :key="u.id" :label="u.realName" :value="u.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期" prop="startDate">
          <el-date-picker v-model="form.startDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="结束日期" prop="endDate">
          <el-date-picker v-model="form.endDate" type="date" value-format="YYYY-MM-DD" style="width: 100%" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" style="width: 100%">
            <el-option v-for="(v, k) in statusMap" :key="k" :label="v" :value="k" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" /></el-form-item>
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
const users = ref([])
const formRef = ref()
const statusMap = { PLANNING: '计划中', RUNNING: '进行中', FINISHED: '已结束' }
const filter = reactive({ keyword: '', status: '' })
const dialog = reactive({ visible: false, id: null })
const form = reactive({ name: '', type: 'NAVIGATION', ownerId: null, description: '', startDate: '', endDate: '', status: 'PLANNING' })
const rules = {
  name: [{ required: true, message: '请输入实验名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }],
  ownerId: [{ required: true, message: '请选择负责人', trigger: 'change' }],
  startDate: [{ required: true, message: '请选择开始日期', trigger: 'change' }],
  endDate: [{ required: true, message: '请选择结束日期', trigger: 'change' }]
}
function statusTag(s) { return { PLANNING: 'info', RUNNING: 'warning', FINISHED: 'success' }[s] || 'info' }

async function load() {
  list.value = await api.get('/experiments', { params: filter })
}
async function loadUsers() {
  users.value = await api.get('/auth/users')
}
function openAdd() {
  dialog.id = null
  Object.assign(form, { name: '', type: 'NAVIGATION', ownerId: users.value[0]?.id || null, description: '', startDate: '', endDate: '', status: 'PLANNING' })
  dialog.visible = true
}
function openEdit(row) {
  dialog.id = row.id
  Object.assign(form, {
    name: row.name, type: row.type, ownerId: row.ownerId, description: row.description || '',
    startDate: row.startDate, endDate: row.endDate, status: row.status
  })
  dialog.visible = true
}
async function submit() {
  await formRef.value.validate()
  if (dialog.id) {
    await api.put(`/experiments/${dialog.id}`, form)
    ElMessage.success('修改成功')
  } else {
    await api.post('/experiments', form)
    ElMessage.success('新增成功')
  }
  dialog.visible = false
  load()
}
async function remove(row) {
  await ElMessageBox.confirm(`确定删除实验 ${row.name} 吗？`, '提示', { type: 'warning' })
  await api.delete(`/experiments/${row.id}`)
  ElMessage.success('删除成功')
  load()
}
onMounted(async () => { await loadUsers(); await load() })
</script>

<style scoped>
.toolbar { display: flex; gap: 12px; margin-bottom: 14px; }
</style>
