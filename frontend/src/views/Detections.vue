<template>
  <el-card shadow="never">
    <div class="toolbar">
      <el-select v-model="filter.taskId" placeholder="全部任务" clearable style="width: 190px" @change="search">
        <el-option v-for="t in tasks" :key="t.id" :label="t.name" :value="t.id" />
      </el-select>
      <el-input v-model="filter.objectClass" placeholder="检测类别，如 chair" clearable style="width: 160px" @keyup.enter="search" />
      <el-input-number v-model="filter.minConfidence" :min="0" :max="1" :step="0.05" :precision="2" controls-position="right" style="width: 130px" />
      <el-button type="primary" icon="Search" @click="search">查询</el-button>
      <el-button type="success" icon="Plus" @click="openAdd">新增检测结果</el-button>
    </div>

    <el-table :data="list" border stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column label="检测图片" width="140">
        <template #default="{ row }">
          <el-image :src="row.imagePath" fit="cover" style="width: 110px; height: 80px; border-radius: 4px" :preview-src-list="[row.imagePath]" preview-teleported />
        </template>
      </el-table-column>
      <el-table-column prop="objectClass" label="检测类别" width="100" />
      <el-table-column label="置信度" width="100">
        <template #default="{ row }">{{ (Number(row.confidence) * 100).toFixed(1) }}%</template>
      </el-table-column>
      <el-table-column prop="taskName" label="所属任务" min-width="140" />
      <el-table-column prop="robotName" label="机器人" width="100" />
      <el-table-column prop="modelVersion" label="模型" width="90" />
      <el-table-column prop="detectedAt" label="检测时间" min-width="165" />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button text type="danger" @click="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination class="pager" background layout="total, prev, pager, next" :total="total"
      :page-size="size" v-model:current-page="page" @current-change="load" />

    <el-dialog v-model="dialog.visible" :title="dialog.id ? '编辑检测结果' : '新增检测结果'" width="520px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="90px">
        <el-form-item label="所属任务" prop="taskId">
          <el-select v-model="form.taskId" style="width: 100%">
            <el-option v-for="t in tasks" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="图片路径" prop="imagePath">
          <el-input v-model="form.imagePath" placeholder="/images/detections/xxx.svg" />
        </el-form-item>
        <el-form-item label="检测类别" prop="objectClass">
          <el-input v-model="form.objectClass" placeholder="如 chair / person" />
        </el-form-item>
        <el-form-item label="置信度" prop="confidence">
          <el-input-number v-model="form.confidence" :min="0" :max="1" :step="0.01" :precision="4" />
        </el-form-item>
        <el-form-item label="模型版本"><el-input v-model="form.modelVersion" placeholder="yolov8n" /></el-form-item>
        <el-form-item label="检测框">
          <div class="bbox">
            <el-input-number v-model="form.bboxX1" :min="0" placeholder="x1" />
            <el-input-number v-model="form.bboxY1" :min="0" placeholder="y1" />
            <el-input-number v-model="form.bboxX2" :min="0" placeholder="x2" />
            <el-input-number v-model="form.bboxY2" :min="0" placeholder="y2" />
          </div>
        </el-form-item>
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
const filter = reactive({ taskId: null, objectClass: '', minConfidence: null })
const dialog = reactive({ visible: false, id: null })
const form = reactive({ taskId: null, imagePath: '', objectClass: '', confidence: 0.9, modelVersion: 'yolov8n', bboxX1: null, bboxY1: null, bboxX2: null, bboxY2: null })
const rules = {
  taskId: [{ required: true, message: '请选择任务', trigger: 'change' }],
  imagePath: [{ required: true, message: '请输入图片路径', trigger: 'blur' }],
  objectClass: [{ required: true, message: '请输入检测类别', trigger: 'blur' }],
  confidence: [{ required: true, message: '请输入置信度', trigger: 'change' }]
}

async function load() {
  const res = await api.get('/detections', { params: { ...filter, page: page.value, size: size.value } })
  list.value = res.list
  total.value = res.total
}
function search() { page.value = 1; load() }
function openAdd() {
  dialog.id = null
  Object.assign(form, { taskId: tasks.value[0]?.id || null, imagePath: '/images/detections/chair_01.svg', objectClass: '', confidence: 0.9, modelVersion: 'yolov8n', bboxX1: null, bboxY1: null, bboxX2: null, bboxY2: null })
  dialog.visible = true
}
function openEdit(row) {
  dialog.id = row.id
  Object.assign(form, {
    taskId: row.taskId, imagePath: row.imagePath, objectClass: row.objectClass,
    confidence: Number(row.confidence), modelVersion: row.modelVersion,
    bboxX1: row.bboxX1, bboxY1: row.bboxY1, bboxX2: row.bboxX2, bboxY2: row.bboxY2
  })
  dialog.visible = true
}
async function submit() {
  await formRef.value.validate()
  if (dialog.id) {
    await api.put(`/detections/${dialog.id}`, form)
    ElMessage.success('修改成功')
  } else {
    await api.post('/detections', form)
    ElMessage.success('新增成功')
  }
  dialog.visible = false
  load()
}
async function remove(row) {
  await ElMessageBox.confirm('确定删除该检测结果吗？', '提示', { type: 'warning' })
  await api.delete(`/detections/${row.id}`)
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
.toolbar { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }
.pager { margin-top: 16px; justify-content: flex-end; }
.bbox { display: flex; gap: 6px; }
.bbox :deep(.el-input-number) { width: 100px; }
</style>
