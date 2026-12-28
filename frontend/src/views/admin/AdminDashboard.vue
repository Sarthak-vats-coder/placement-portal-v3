<template>
  <div class="dashboard-page admin-overview">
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
      <div class="metrics-grid admin-readings" aria-label="Placement statistics">
        <RouterLink v-for="metric in metrics" :key="metric.label" :to="metric.link" class="metric-card">
          <span class="metric-label">{{ metric.label }}</span>
          <strong class="metric-value">{{ metric.value }}</strong>
          <span class="metric-meta">{{ metric.detail }}</span>
        </RouterLink>
      </div>

      <div class="dashboard-grid admin-operations">
        <section class="dashboard-panel admin-pipeline" v-if="pipelineStages.length">
          <header class="section-heading">
            <div>
              <h2>Recruitment pipeline</h2>
              <p>Applications across all companies</p>
            </div>
            <div class="pipeline-reading">
              <strong>{{ applicationCount }}</strong>
              <span>Applications</span>
            </div>
          </header>
          <ol class="pipeline admin-stage-list">
            <li v-for="stage in pipelineStages" :key="stage.key" class="pipeline-stage">
              <span class="stage-name">{{ stage.label }}</span>
              <div class="pipeline-track" aria-hidden="true">
                <div class="pipeline-bar" :style="{ width: stage.share + '%' }"></div>
              </div>
              <strong class="stage-count">{{ stage.count }}</strong>
            </li>
          </ol>
        </section>

        <section class="dashboard-panel admin-queue">
          <header class="section-heading">
            <div>
              <h2>Needs review</h2>
              <p>Items awaiting approval</p>
            </div>
            <div class="queue-reading">{{ pendingCompanies.length + pendingJobs.length }}</div>
          </header>
          <ul class="review-list" v-if="reviewItems.length">
            <li v-for="item in reviewItems" :key="item.key" class="review-item">
              <RouterLink :to="item.link">
                <span><strong>{{ item.title }}</strong><small>{{ item.detail }}</small></span>
                <span class="queue-action"><span class="badge bg-warning">Pending</span><i class="bi bi-chevron-right" aria-hidden="true"></i></span>
              </RouterLink>
            </li>
          </ul>
          <div class="view-state" v-else>You’re all caught up. No pending approvals.</div>
        </section>
      </div>

      <section class="dashboard-section admin-approval-ledger">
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

      <section class="dashboard-section admin-approval-ledger">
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

<style scoped>
.admin-readings {
  gap: 0;
  border: 1px solid var(--color-rule);
  border-radius: var(--radius-card);
  background: var(--color-paper-2);
}
.admin-readings .metric-card {
  background: transparent;
  border: 0;
  border-radius: 0;
  padding: var(--space-lg);
  min-width: 0;
}
.admin-readings .metric-card + .metric-card { border-left: 1px solid var(--color-rule); }
.admin-readings .metric-card:hover { background: var(--color-paper-3); }
.admin-readings .metric-card:first-child { border-radius: var(--radius-card) 0 0 var(--radius-card); }
.admin-readings .metric-card:last-child { border-radius: 0 var(--radius-card) var(--radius-card) 0; }
.admin-readings .metric-value { font-family: var(--font-outlier); font-weight: 400; font-size: clamp(1.75rem, 3vw, 2.5rem); color: var(--color-ink); font-variant-numeric: tabular-nums; }
.admin-operations {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr);
  gap: 1px;
  background: var(--color-rule);
  border: 1px solid var(--color-rule);
  border-radius: var(--radius-card);
  overflow: clip;
  align-items: stretch;
}
.admin-operations:not(:has(.admin-pipeline)) { grid-template-columns: minmax(0, 1fr); }
.admin-operations .dashboard-panel { border: 0; border-radius: 0; padding: var(--space-lg); min-width: 0; }
.admin-operations .section-heading { align-items: flex-start; gap: var(--space-md); padding-bottom: var(--space-md); border-bottom: 1px solid var(--color-rule); }
.pipeline-reading { display: grid; justify-items: end; flex-shrink: 0; }
.pipeline-reading strong { color: var(--color-cool); font-family: var(--font-outlier); font-weight: 400; font-size: 2rem; line-height: 1; font-variant-numeric: tabular-nums; }
.pipeline-reading span { color: var(--color-muted); font-size: var(--text-xs); }
.admin-stage-list { gap: var(--space-sm); padding-top: var(--space-md); }
.admin-stage-list .pipeline-stage {
  display: grid;
  grid-template-columns: minmax(105px, 1fr) minmax(0, 1.25fr) 3ch;
  align-items: center;
  gap: var(--space-md);
  min-height: 32px;
}
.admin-stage-list .stage-name { font-size: var(--text-sm); color: var(--color-ink-2); }
.admin-stage-list .pipeline-track { height: 14px; background: var(--color-paper-3); border-radius: 3px; }
.admin-stage-list .pipeline-bar { background: var(--color-cool); border-radius: 3px; }
.admin-stage-list .stage-count { font-family: var(--font-outlier); font-weight: 400; color: var(--color-cool); text-align: right; font-variant-numeric: tabular-nums; }
.queue-reading { color: var(--color-cool); font-family: var(--font-outlier); font-weight: 400; font-size: 2rem; line-height: 1; font-variant-numeric: tabular-nums; }
.admin-queue .review-list { margin: 0; }
.admin-queue .review-item { padding: 0; }
.admin-queue .review-item > a { padding: var(--space-sm) var(--space-2xs); color: var(--color-ink); text-decoration: none; }
.admin-queue .review-item > a:hover { background: var(--color-paper-3); }
.admin-queue .review-item strong { font-weight: 500; }
.queue-action { display: flex; align-items: center; gap: var(--space-2xs); flex-shrink: 0; }
.queue-action i { color: var(--color-muted); }
.admin-approval-ledger { margin-top: var(--space-xl); }
.admin-approval-ledger > .section-heading { margin-bottom: var(--space-sm); }
@media (max-width: 1080px) {
  .admin-operations { grid-template-columns: 1fr; }
}
@media (max-width: 700px) {
  .admin-readings { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .admin-readings .metric-card { border-radius: 0; padding: var(--space-md); }
  .admin-readings .metric-card:nth-child(odd) { border-left: 0; }
  .admin-readings .metric-card:nth-child(n + 3) { border-top: 1px solid var(--color-rule); }
  .admin-operations .dashboard-panel { padding: var(--space-md); }
}
</style>
