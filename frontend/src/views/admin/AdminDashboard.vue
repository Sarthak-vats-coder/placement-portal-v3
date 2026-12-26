<template>
  <div class="dashboard-page">
    <header class="dashboard-heading">
      <div>
        <h1>Placement overview</h1>
        <p class="dashboard-intro">Monitor campus recruitment and review outstanding approvals.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/admin/placements">
        View placements
      </RouterLink>
    </header>

    <div v-if="loading" class="view-state" role="status">Loading placement overview.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>

    <template v-else>
      <div class="metrics-grid">
        <RouterLink v-for="metric in metrics" :key="metric.label" :to="metric.link" class="metric-card">
          <span class="metric-label">{{ metric.label }}</span>
          <strong class="metric-value">{{ metric.value }}</strong>
          <span class="metric-meta">{{ metric.detail }}</span>
        </RouterLink>
      </div>

      <div class="dashboard-grid">
        <section class="dashboard-panel" v-if="pipelineStages.length">
          <header class="section-heading">
            <div>
              <h2>Recruitment pipeline</h2>
              <p>{{ applicationCount }} applications across all companies</p>
            </div>
          </header>
          <ol class="pipeline">
            <li v-for="stage in pipelineStages" :key="stage.key" class="pipeline-stage">
              <div class="pipeline-stage-label">
                <span>{{ stage.label }}</span>
                <strong>{{ stage.count }}</strong>
              </div>
              <div class="pipeline-track" aria-hidden="true">
                <div class="pipeline-bar" :style="{ width: stage.share + '%' }"></div>
              </div>
            </li>
          </ol>
        </section>

        <section class="dashboard-panel">
          <header class="section-heading">
            <div>
              <h2>Needs review</h2>
              <p>{{ pendingCompanies.length + pendingJobs.length }} items awaiting approval</p>
            </div>
          </header>
          <ul class="review-list" v-if="reviewItems.length">
            <li v-for="item in reviewItems" :key="item.key" class="review-item">
              <RouterLink :to="item.link">
                <span><strong>{{ item.title }}</strong><small>{{ item.detail }}</small></span>
                <span class="badge bg-warning">Pending</span>
              </RouterLink>
            </li>
          </ul>
          <div class="view-state" v-else>You're all caught up. No pending approvals.</div>
        </section>
      </div>

      <section class="dashboard-section">
        <header class="section-heading">
          <h2>Company approvals</h2>
          <RouterLink to="/admin/companies">All companies</RouterLink>
        </header>
        <DataTable title="Pending companies" :columns="companyColumns" :rows="pendingCompanies">
          <template #approval_status="{ row }">
            <span class="badge bg-warning">{{ row.approval_status === 'PENDING' ? 'Pending' : row.approval_status }}</span>
          </template>
          <template #actions="{ row }">
            <RouterLink class="btn btn-sm btn-outline-primary" :to="`/admin/company/${row.id}`">Review</RouterLink>
          </template>
        </DataTable>
      </section>

      <section class="dashboard-section">
        <header class="section-heading">
          <h2>Job approvals</h2>
          <RouterLink to="/admin/jobs">All job posts</RouterLink>
        </header>
        <DataTable title="Pending job posts" :columns="jobColumns" :rows="pendingJobs">
          <template #approval_status>
            <span class="badge bg-warning">Pending</span>
          </template>
          <template #actions="{ row }">
            <RouterLink class="btn btn-sm btn-outline-primary" :to="`/admin/job/${row.id}`">Review</RouterLink>
          </template>
        </DataTable>
      </section>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../../services/api'
import DataTable from '../../components/DataTable.vue'

const stats = ref({})
const loading = ref(true)
const loadError = ref('')
const pendingCompanies = computed(() => stats.value.pending_companies || [])
const pendingJobs = computed(() => stats.value.pending_job_posts || [])

const metrics = computed(() => [
  {
    label: 'Active students',
    value: stats.value.students?.active ?? 0,
    detail: `${stats.value.students?.blacklisted ?? 0} blacklisted`,
    link: '/admin/students',
  },
  {
    label: 'Approved companies',
    value: stats.value.companies?.approved ?? 0,
    detail: `${stats.value.companies?.pending ?? 0} pending approval`,
    link: '/admin/companies',
  },
  {
    label: 'Open positions',
    value: stats.value.jobs?.active ?? 0,
    detail: `${stats.value.jobs?.pending ?? 0} pending approval`,
    link: '/admin/jobs',
  },
  {
    label: 'Total placements',
    value: stats.value.placements?.total ?? 0,
    detail: 'Placement records',
    link: '/admin/placements',
  },
])

const stageLabels = [
  ['APPLIED', 'Applied'],
  ['SHORTLISTED', 'Shortlisted'],
  ['INTERVIEW_SCHEDULED', 'Interview scheduled'],
  ['SELECTED', 'Selected'],
  ['PLACED', 'Placed'],
  ['REJECTED', 'Rejected'],
]
const counts = computed(() => stats.value.application_status_counts)
const applicationCount = computed(() => Object.values(counts.value || {}).reduce((sum, value) => sum + Number(value || 0), 0))
const pipelineStages = computed(() => counts.value ? stageLabels.map(([key, label]) => ({
  key,
  label,
  count: counts.value[key] || 0,
  share: applicationCount.value ? (counts.value[key] || 0) * 100 / applicationCount.value : 0,
})) : [])

const reviewItems = computed(() => [
  ...pendingCompanies.value.map(company => ({
    key: `company-${company.id}`,
    title: company.name,
    detail: 'Company registration',
    link: `/admin/company/${company.id}`,
  })),
  ...pendingJobs.value.map(job => ({
    key: `job-${job.id}`,
    title: job.title,
    detail: job.company_name,
    link: `/admin/job/${job.id}`,
  })),
].slice(0, 5))

const companyColumns = [
  { key: 'name', label: 'Company' },
  { key: 'email', label: 'Email' },
  { key: 'approval_status', label: 'Status' },
  { key: 'actions', label: 'Actions' },
]
const jobColumns = [
  { key: 'title', label: 'Title' },
  { key: 'company_name', label: 'Company' },
  { key: 'position', label: 'Position' },
  { key: 'approval_status', label: 'Status' },
  { key: 'actions', label: 'Actions' },
]

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    stats.value = (await api.get('/admin/dashboard')).data
  } catch {
    loadError.value = 'Unable to load the placement overview.'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>
