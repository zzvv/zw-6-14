<template>
  <div>
    <h2>我的订单</h2>
    <el-table :data="orders" border>
      <el-table-column prop="order_no" label="订单号" width="180" />
      <el-table-column prop="service_name" label="服务" />
      <el-table-column prop="address" label="地址" />
      <el-table-column prop="service_date" label="服务时间" width="160" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="total_amount" label="金额" width="100" />
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button v-if="row.status === 'completed' && !row.rating" size="small" @click="openReview(row)">评价</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="评价" width="500px">
      <el-form :model="reviewForm" label-width="100px">
        <el-form-item label="服务态度">
          <el-rate v-model="reviewForm.rating_attitude" show-text />
        </el-form-item>
        <el-form-item label="专业技能">
          <el-rate v-model="reviewForm.rating_skill" show-text />
        </el-form-item>
        <el-form-item label="准时程度">
          <el-rate v-model="reviewForm.rating_punctuality" show-text />
        </el-form-item>
        <el-form-item label="加权总分">
          <el-rate :model-value="weightedScore" disabled show-text />
          <span style="margin-left: 8px; color: #909399; font-size: 12px">
            （态度40% + 技能40% + 准时20%）
          </span>
        </el-form-item>
        <el-form-item label="评价内容">
          <el-input v-model="reviewForm.review" type="textarea" :rows="3" placeholder="请输入您的评价..." />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitReview">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const orders = ref([])
const dialogVisible = ref(false)
const currentOrder = ref(null)
const reviewForm = ref({ rating_attitude: 5, rating_skill: 5, rating_punctuality: 5, review: '' })

const weightedScore = computed(() => {
  const { rating_attitude, rating_skill, rating_punctuality } = reviewForm.value
  return Math.round(rating_attitude * 0.4 + rating_skill * 0.4 + rating_punctuality * 0.2)
})

onMounted(async () => {
  orders.value = await request.get('/orders/my')
})

function statusType(s) {
  const map = { pending: 'warning', assigned: 'info', accepted: 'primary', in_service: '', completed: 'success', cancelled: 'danger' }
  return map[s] || 'info'
}
function statusLabel(s) {
  const map = { pending: '待分配', assigned: '已分配', accepted: '已接受', in_service: '服务中', completed: '已完成', cancelled: '已取消' }
  return map[s] || s
}

function openReview(row) {
  currentOrder.value = row
  reviewForm.value = { rating_attitude: 5, rating_skill: 5, rating_punctuality: 5, review: '' }
  dialogVisible.value = true
}

async function submitReview() {
  await request.post('/orders/' + currentOrder.value.id + '/review', reviewForm.value)
  ElMessage.success('评价成功')
  dialogVisible.value = false
  orders.value = await request.get('/orders/my')
}
</script>
