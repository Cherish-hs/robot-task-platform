<template>
  <el-card shadow="never">
    <div class="toolbar">
      <el-input v-model="filter.keyword" placeholder="名称 / 序列号" clearable style="width: 170px" @keyup.enter="load" />
      <el-select v-model="filter.status" placeholder="全部状态" clearable style="width: 150px" @change="load">
        <el-option v-for="(v, k) in statusMap" :key="k" :label="v" :value="k" />
      </el-select>
      <el-button type="primary" icon="Search" @click="load">查询</el-button>
      <el-button type="success" icon="Plus" @click="openAdd">新增机器人</el-button>
    </div>

    <el-table :data="list" border stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="名称" width="110" />
      <el-table-column prop="model" label="型号" min-width="150" />
      <el-table-column prop="serialNo" label="序列号" width="120" />
      <el-table-column label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="statusTag(row.status)">{{ statusMap[row.status] || row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="battery" label="电量%" width="80" />
      <el-table-column label="位置" width="130">
        <template #default="{ row }">({{ row.positionX }}, {{ row.positionY }})</template>
      </el-table-column>
      <el-table-column prop="ipAddress" label="IP" width="120" />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button text type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialog.visible" :title="dialog.id ? '编辑机器人' : '新增机器人'" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="型号" prop="model"><el-input v-model="form.model" placeholder="如 TurtleBot3 Burger" /></el-form-item>
        <el-form-item label="序列号" prop="serialNo"><el-input v-model="form.serialNo" placeholder="如 TB3-005" /></el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" style="width: 100%">
            <el-option v-for="(v, k) in statusMap" :key="k" :label="v" :value="k" />
          </el-select>
        </el-form-item>
        <el-form-item label="电量">
          <el-input-number v-model="form.battery" :min="0" :max="100" :precision="2" />
        </el-form-item>
        <el-form-item label="X 坐标"><el-input-number v-model="form.positionX" :precision="3" :step="0.5" /></el-form-item>
        <el-form-item label="Y 坐标"><el-input-number v-model="form.positionY" :precision="3" :step="0.5" /></el-form-item>
        <el-form-item label="IP 地址"><el-input v-model="form.ipAddress" /></el-form-item>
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
const formRef = ref()
const statusMap = { IDLE: '空闲', BUSY: '忙碌', OFFLINE: '离线', ERROR: '异常' }
const filter = reactive({ keyword: '', status: '' })
const dialog = reactive({ visible: false, id: null })
const form = reactive({ name: '', model: '', serialNo: '', status: 'OFFLINE', battery: 100, positionX: 0, positionY: 0, ipAddress: '', remark: '' })
const rules = {
  name: [{ required: true, message: '请输入机器人名称', trigger: 'blur' }],
  model: [{ required: true, message: '请输入型号', trigger: 'blur' }],
  serialNo: [{ required: true, message: '请输入序列号', trigger: 'blur' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }]
}
function statusTag(s) { return { IDLE: 'success', BUSY: 'warning', OFFLINE: 'info', ERROR: 'danger' }[s] || 'info' }

async function load() {
  list.value = await api.get('/robots', { params: filter })
}
function openAdd() {
  dialog.id = null
  Object.assign(form, { name: '', model: '', serialNo: '', status: 'OFFLINE', battery: 100, positionX: 0, positionY: 0, ipAddress: '', remark: '' })
  dialog.visible = true
}
function openEdit(row) {
  dialog.id = row.id
  Object.assign(form, {
    name: row.name, model: row.model, serialNo: row.serialNo, status: row.status,
    battery: Number(row.battery), positionX: Number(row.positionX), positionY: Number(row.positionY),
    ipAddress: row.ipAddress || '', remark: row.remark || ''
  })
  dialog.visible = true
}
async function submit() {
  await formRef.value.validate()
  if (dialog.id) {
    await api.put(`/robots/${dialog.id}`, form)
    ElMessage.success('修改成功')
  } else {
    await api.post('/robots', form)
    ElMessage.success('新增成功')
  }
  dialog.visible = false
  load()
}
async function remove(row) {
  await ElMessageBox.confirm(`确定删除机器人 ${row.name} 吗？`, '提示', { type: 'warning' })
  await api.delete(`/robots/${row.id}`)
  ElMessage.success('删除成功')
  load()
}
onMounted(load)
</script>

<style scoped>
.toolbar { display: flex; gap: 12px; margin-bottom: 14px; }
</style>
