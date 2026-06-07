<template>
  <div>
    <h2 style="margin-bottom: 20px">我的档案</h2>
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card>
          <template #header>
            <div style="display: flex; align-items: center; justify-content: space-between">
              <span style="font-weight: bold">个人信息</span>
              <el-button size="small" type="primary" @click="editVisible = true">编辑</el-button>
            </div>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="姓名">{{ profile.real_name || user?.real_name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="性别">{{ profile.gender === 'male' ? '男' : '女' }}</el-descriptions-item>
            <el-descriptions-item label="年龄">{{ profile.age || '-' }}</el-descriptions-item>
            <el-descriptions-item label="从业年限">{{ profile.experience || 0 }} 年</el-descriptions-item>
            <el-descriptions-item label="服务区域">{{ profile.service_area || '-' }}</el-descriptions-item>
            <el-descriptions-item label="技能">{{ profile.skills || '-' }}</el-descriptions-item>
            <el-descriptions-item label="审核状态">
              <el-tag :type="statusType(profile.status)">{{ statusLabel(profile.status) }}</el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
      <el-col :span="16">
        <el-card style="margin-bottom: 20px">
          <template #header>
            <span style="font-weight: bold">综合评分概览</span>
          </template>
          <el-row :gutter="20">
            <el-col :span="6">
              <div style="text-align: center">
                <div style="font-size: 36px; font-weight: bold; color: #409EFF">{{ ratings.avg_rating?.toFixed(1) }}</div>
                <el-rate :model-value="Number(ratings.avg_rating)" disabled />
                <div style="color: #909399; font-size: 12px; margin-top: 4px">综合总分</div>
                <div style="color: #606266; font-size: 12px">共 {{ ratings.review_count }} 条评价</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div style="text-align: center">
                <div style="font-size: 24px; font-weight: bold; color: #67C23A">{{ ratings.avg_attitude?.toFixed(1) }}</div>
                <el-rate :model-value="Number(ratings.avg_attitude)" disabled size="small" />
                <div style="color: #909399; font-size: 12px; margin-top: 4px">服务态度</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div style="text-align: center">
                <div style="font-size: 24px; font-weight: bold; color: #E6A23C">{{ ratings.avg_skill?.toFixed(1) }}</div>
                <el-rate :model-value="Number(ratings.avg_skill)" disabled size="small" />
                <div style="color: #909399; font-size: 12px; margin-top: 4px">专业技能</div>
              </div>
            </el-col>
            <el-col :span="6">
              <div style="text-align: center">
                <div style="font-size: 24px; font-weight: bold; color: #909399">{{ ratings.avg_punctuality?.toFixed(1) }}</div>
                <el-rate :model-value="Number(ratings.avg_punctuality)" disabled size="small" />
                <div style="color: #909399; font-size: 12px; margin-top: 4px">准时程度</div>
              </div>
            </el-col>
          </el-row>
        </el-card>

        <el-card style="margin-bottom: 20px">
          <template #header>
            <span style="font-weight: bold">评分分布</span>
          </template>
          <el-row :gutter="20">
            <el-col :span="8">
              <div style="font-weight: 500; margin-bottom: 10px">服务态度</div>
              <div v-for="i in [5, 4, 3, 2, 1]" :key="'a' + i" style="display: flex; align-items: center; margin-bottom: 6px">
                <span style="width: 30px; font-size: 12px; color: #606266">{{ i }}星</span>
                <el-progress :percentage="percent(ratings.attitude_dist, i - 1)" :stroke-width="10" :show-text="false" style="flex: 1; margin: 0 8px" />
                <span style="width: 30px; font-size: 12px; color: #909399; text-align: right">{{ ratings.attitude_dist?.[i - 1] || 0 }}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div style="font-weight: 500; margin-bottom: 10px">专业技能</div>
              <div v-for="i in [5, 4, 3, 2, 1]" :key="'s' + i" style="display: flex; align-items: center; margin-bottom: 6px">
                <span style="width: 30px; font-size: 12px; color: #606266">{{ i }}星</span>
                <el-progress :percentage="percent(ratings.skill_dist, i - 1)" :stroke-width="10" :show-text="false" style="flex: 1; margin: 0 8px" />
                <span style="width: 30px; font-size: 12px; color: #909399; text-align: right">{{ ratings.skill_dist?.[i - 1] || 0 }}</span>
              </div>
            </el-col>
            <el-col :span="8">
              <div style="font-weight: 500; margin-bottom: 10px">准时程度</div>
              <div v-for="i in [5, 4, 3, 2, 1]" :key="'p' + i" style="display: flex; align-items: center; margin-bottom: 6px">
                <span style="width: 30px; font-size: 12px; color: #606266">{{ i }}星</span>
                <el-progress :percentage="percent(ratings.punctuality_dist, i - 1)" :stroke-width="10" :show-text="false" style="flex: 1; margin: 0 8px" />
                <span style="width: 30px; font-size: 12px; color: #909399; text-align: right">{{ ratings.punctuality_dist?.[i - 1] || 0 }}</span>
              </div>
            </el-col>
          </el-row>
        </el-card>

        <el-card>
          <template #header>
            <span style="font-weight: bold">最近评价</span>
          </template>
          <el-timeline>
            <el-timeline-item v-for="r in ratings.recent_reviews" :key="r.order_id" :timestamp="formatDate(r.created_at)">
              <div style="background: #f5f7fa; padding: 12px; border-radius: 4px">
                <div style="margin-bottom: 8px">
                  <el-tag type="primary" size="small" style="margin-right: 8px">订单 {{ r.order_no }}</el-tag>
                  <el-rate :model-value="r.rating" disabled size="small" />
                  <span style="margin-left: 8px; color: #409EFF; font-weight: bold">{{ r.rating }}分</span>
                </div>
                <el-row :gutter="16" style="margin-bottom: 8px">
                  <el-col :span="8">
                    <span style="color: #67C23A">态度：</span>
                    <el-rate :model-value="r.rating_attitude" disabled size="small" />
                  </el-col>
                  <el-col :span="8">
                    <span style="color: #E6A23C">技能：</span>
                    <el-rate :model-value="r.rating_skill" disabled size="small" />
                  </el-col>
                  <el-col :span="8">
                    <span style="color: #909399">准时：</span>
                    <el-rate :model-value="r.rating_punctuality" disabled size="small" />
                  </el-col>
                </el-row>
                <div v-if="r.review" style="color: #606266">{{ r.review }}</div>
              </div>
            </el-timeline-item>
            <div v-if="!ratings.recent_reviews?.length" style="text-align: center; color: #909399; padding: 20px">
              暂无评价
            </div>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="editVisible" title="编辑档案" width="500px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="性别">
          <el-radio-group v-model="editForm.gender">
            <el-radio value="male">男</el-radio>
            <el-radio value="female">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="年龄">
          <el-input-number v-model="editForm.age" :min="18" :max="70" />
        </el-form-item>
        <el-form-item label="从业年限">
          <el-input-number v-model="editForm.experience" :min="0" :max="50" />
        </el-form-item>
        <el-form-item label="服务区域">
          <el-input v-model="editForm.service_area" placeholder="如：朝阳区、海淀区" />
        </el-form-item>
        <el-form-item label="技能">
          <el-input v-model="editForm.skills" type="textarea" :rows="2" placeholder="如：保洁、月嫂、老人护理" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" @click="submitEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import request from '../../api/request'
import { useUserStore } from '../../stores/user'
import { ElMessage } from 'element-plus'

const store = useUserStore()
const user = computed(() => store.user)
const profile = ref({})
const ratings = ref({
  avg_rating: 5,
  avg_attitude: 5,
  avg_skill: 5,
  avg_punctuality: 5,
  review_count: 0,
  attitude_dist: [0, 0, 0, 0, 0],
  skill_dist: [0, 0, 0, 0, 0],
  punctuality_dist: [0, 0, 0, 0, 0],
  recent_reviews: []
})
const editVisible = ref(false)
const editForm = ref({})

onMounted(async () => {
  await loadData()
})

async function loadData() {
  profile.value = await request.get('/worker/profile')
  ratings.value = await request.get('/worker/ratings')
}

function statusType(s) {
  const map = { pending: 'warning', approved: 'success', rejected: 'danger' }
  return map[s] || 'info'
}
function statusLabel(s) {
  const map = { pending: '待审核', approved: '已通过', rejected: '已拒绝' }
  return map[s] || s
}
function percent(dist, idx) {
  if (!dist || !dist.length) return 0
  const total = dist.reduce((a, b) => a + b, 0)
  if (!total) return 0
  return Math.round(dist[idx] / total * 100)
}
function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleString('zh-CN')
}

function openEdit() {
  editForm.value = { ...profile.value }
  editVisible.value = true
}

async function submitEdit() {
  await request.put('/worker/profile', editForm.value)
  ElMessage.success('保存成功')
  editVisible.value = false
  await loadData()
}
</script>
