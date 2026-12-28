<template>
  <div class="dashboard-page">
    <header class="dashboard-heading">
      <div>
        <h1>Recruitment overview</h1>
        <p class="dashboard-intro">{{ company.name || 'Your company' }} recruitment activity.</p>
      </div>
      <RouterLink class="btn btn-primary" to="/company/job/create">
        Create job post
      </RouterLink>
    </header>

    <div v-if="loading" class="view-state" role="status">Loading your recruitment overview.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>

    <template v-else>
      <div class="recruitment-ledger">
        <section class="ledger-reading" aria-label="Recruitment metrics">
          <RouterLink :to="metrics[1].link" class="reading-link">
            <span class="metric-label">{{ metrics[1].label }}</span>
            <strong class="reading-total">{{ metrics[1].value }}</strong>
            <span class="metric-meta">{{ metrics[1].detail }}</span>
          </RouterLink>
          <div class="ledger-metrics">
            <RouterLink v-for="metric in [metrics[0], metrics[2], metrics[3]]" :key="metric.label" :to="metric.link" class="ledger-metric">
              <strong class="ledger-metric-value">{{ metric.value }}</strong>
              <span class="ledger-metric-copy"><span class="metric-label">{{ metric.label }}</span><small class="metric-meta">{{ metric.detail }}</small></span>
              <i class="bi bi-chevron-right" aria-hidden="true"></i>
            </RouterLink>
          </div>
        </section>

        <section class="ledger-pipeline" aria-label="Hiring pipeline">
          <header class="section-heading">
            <div>
              <h2>Your hiring pipeline</h2>
              <p>{{ applications.length }} applications across your job posts</p>
            </div>
            <RouterLink to="/company/history">All candidates</RouterLink>
          </header>
          <ol class="pipeline ledger-stages">
            <li v-for="stage in pipeline" :key="stage.key" class="ledger-stage">
              <span class="ledger-stage-name">{{ stage.label }}</span>
              <div class="ledger-track" aria-hidden="true">
                <div class="ledger-bar" :class="`ledger-${stage.key.toLowerCase()}`" :style="{ inlineSize: stage.share + '%' }"></div>
              </div>
              <strong class="ledger-stage-count">{{ stage.count }}</strong>
            </li>
          </ol>
        </section>
      </div>

      <section class="shortlist-ledger dashboard-section">
        <header class="section-heading">
          <div>
            <h2>Shortlist</h2>
            <p>Candidates awaiting the next step</p>
          </div>
          <RouterLink to="/company/history">All candidates</RouterLink>
        </header>
        <ul class="review-list" v-if="shortlistedApplications.length">
          <li v-for="candidate in shortlistedApplications" :key="candidate.id" class="review-item">
            <RouterLink :to="`/company/application/${candidate.id}`">
              <span class="candidate-initial" aria-hidden="true">{{ candidate.student_name?.charAt(0) }}</span>
              <span class="candidate-copy"><strong>{{ candidate.student_name }}</strong><small>{{ candidate.job_title }}</small></span>
              <span class="status-badge status-shortlisted">Shortlisted</span>
              <i class="bi bi-chevron-right" aria-hidden="true"></i>
            </RouterLink>
          </li>
        </ul>
        <div v-else class="view-state">No shortlisted candidates.</div>
      </section>

      <section class="dashboard-section" id="jobs">
        <header class="section-heading">
          <h2>Published job posts</h2>
          <RouterLink to="/company/job/create">Add a job post</RouterLink>
        </header>
        <DataTable title="Job posts" :columns="jobPostColumns" :rows="jobPosts">
          <template #active_status="{ row }">
            <span class="badge" :class="row.active_status ? 'bg-success' : 'bg-secondary'">{{ row.active_status ? 'Active' : 'Closed' }}</span>
          </template>
          <template #approval_status="{ row }">
            <span class="status-badge" :class="`status-${row.approval_status.toLowerCase()}`">{{ formatStatus(row.approval_status) }}</span>
          </template>
          <template #actions="{ row }">
            <RouterLink class="btn btn-sm btn-outline-primary" :to="`/company/job/${row.id}`">Manage</RouterLink>
          </template>
        </DataTable>
      </section>

      <section class="dashboard-section">
        <DetailsCard title="Company details" :fields="companyFields" :actions="[]" />
      </section>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../../services/api'
import DataTable from '../../components/DataTable.vue'
import DetailsCard from '../../components/DetailsCard.vue'

const loading = ref(true)
const loadError = ref('')
const company = ref({})
const jobPosts = ref([])
const applications = ref([])
const shortlistedApplications = ref([])

const statusLabels = {
  APPLIED: 'Applied',
  SHORTLISTED: 'Shortlisted',
  INTERVIEW_SCHEDULED: 'Interview scheduled',
  SELECTED: 'Selected',
  PLACED: 'Placed',
  REJECTED: 'Rejected',
}
const count = status => applications.value.filter(application => application.status === status).length
const formatStatus = status => statusLabels[status] || status.charAt(0) + status.slice(1).toLowerCase()
const metrics = computed(() => [
  {
    label: 'Active job posts',
    value: jobPosts.value.filter(job => job.active_status && job.approval_status === 'APPROVED').length,
    detail: `${jobPosts.value.filter(job => job.approval_status === 'PENDING').length} pending approval`,
    link: '/company/dashboard#jobs',
  },
  { label: 'Applications', value: applications.value.length, detail: 'Candidates across all jobs', link: '/company/history' },
  { label: 'Shortlisted', value: shortlistedApplications.value.length, detail: 'Awaiting next steps', link: '/company/history' },
  { label: 'Confirmed hires', value: count('PLACED'), detail: 'Confirmed placements', link: '/company/history' },
])
const pipeline = computed(() => Object.entries(statusLabels).map(([key, label]) => ({
  key,
  label,
  count: count(key),
  share: applications.value.length ? count(key) * 100 / applications.value.length : 0,
})))

const companyFields = computed(() => [
  { label: 'Name', value: company.value.name, key: 'name' },
  { label: 'Website', value: company.value.website, key: 'website' },
  { label: 'Industry', value: company.value.industry, key: 'industry' },
  { label: 'Description', value: company.value.description, key: 'description', span: 12 },
  { label: 'Email', value: company.value.email, key: 'email' },
  { label: 'Phone number', value: company.value.phone_no, key: 'phone_no' },
])

const jobPostColumns = [
  { key: 'title', label: 'Title' },
  { key: 'active_status', label: 'Status' },
  { key: 'approval_status', label: 'Approval' },
  { key: 'actions', label: 'Actions' },
]

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const [dashboard, history] = await Promise.all([api.get('/company/dashboard'), api.get('/company/history')])
    company.value = dashboard.data.company || {}
    jobPosts.value = dashboard.data.job_posts || []
    shortlistedApplications.value = dashboard.data.shortlisted_applications || []
    applications.value = history.data.applications || []
  } catch {
    loadError.value = 'Unable to load your recruitment overview.'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.recruitment-ledger {
  display: grid;
  grid-template-columns: minmax(0, .84fr) minmax(0, 1.16fr);
  border: var(--rule-hair) solid var(--color-rule);
  border-radius: var(--radius-card);
  background: var(--color-paper-2);
  margin-bottom: var(--space-lg);
  min-width: 0;
}
.ledger-reading { padding: var(--space-lg); border-right: var(--rule-hair) solid var(--color-rule); }
.reading-link { display: grid; gap: var(--space-xs); color: var(--color-ink); text-decoration: none; border-bottom: var(--rule-hair) solid var(--color-rule); padding-bottom: var(--space-lg); }
.reading-link:hover { color: var(--color-accent); }
.reading-total { font-family: var(--font-outlier); color: var(--color-cool); font-weight: 400; font-size: clamp(3.25rem, 6vw, 5rem); line-height: .96; letter-spacing: -.06em; font-variant-numeric: tabular-nums; }
.ledger-metrics { display: grid; }
.ledger-metric { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; align-items: center; gap: var(--space-md); border-bottom: var(--rule-hair) solid var(--color-rule); padding: var(--space-md) 0; text-decoration: none; color: var(--color-ink); }
.ledger-metric:last-child { border-bottom: 0; padding-bottom: 0; }
.ledger-metric:hover { color: var(--color-accent); }
.ledger-metric-value { min-width: 2ch; font-family: var(--font-outlier); font-size: 1.4rem; font-weight: 400; color: var(--color-cool); font-variant-numeric: tabular-nums; }
.ledger-metric-copy { display: grid; gap: var(--space-2xs); }
.ledger-metric-copy .metric-label { color: var(--color-ink); }
.ledger-metric i { color: var(--color-muted); }
.ledger-pipeline { padding: var(--space-lg); min-width: 0; }
.ledger-stages { list-style: none; padding: 0; margin: 0; }
.ledger-stage { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr) 3ch; gap: var(--space-md); align-items: center; border-bottom: var(--rule-hair) solid var(--color-rule); padding: var(--space-md) 0; }
.ledger-stage:last-child { border-bottom: 0; }
.ledger-stage-name { font-size: var(--text-sm); color: var(--color-ink-2); }
.ledger-track { height: 8px; background: var(--color-paper-3); border-radius: var(--radius-pill); overflow: clip; }
.ledger-bar { min-height: 8px; background: var(--color-cool); border-radius: var(--radius-pill); }
.ledger-bar.ledger-rejected { background: var(--color-bad); }
.ledger-stage-count { font-variant-numeric: tabular-nums; font-family: var(--font-outlier); font-size: var(--text-sm); text-align: right; color: var(--color-cool); font-weight: 400; }
.shortlist-ledger { border-top: var(--rule-hair) solid var(--color-rule); padding-top: var(--space-lg); }
.shortlist-ledger .review-list { border: var(--rule-hair) solid var(--color-rule); border-radius: var(--radius-card); background: var(--color-paper-2); }
.shortlist-ledger .review-item { padding: 0; }
.shortlist-ledger .review-item > a { display: grid; grid-template-columns: auto minmax(0, 1fr) auto auto; gap: var(--space-md); padding: var(--space-md) var(--space-lg); }
.shortlist-ledger .review-item > a:hover { background: var(--color-paper-3); }
.candidate-initial { display: grid; place-items: center; width: 36px; height: 36px; font-weight: 500; color: var(--color-accent); background: var(--color-accent-soft); border: var(--rule-hair) solid var(--color-rule); border-radius: var(--radius-pill); }
.candidate-copy { min-width: 0; overflow-wrap: anywhere; }
@media(max-width: 900px) {
  .recruitment-ledger { grid-template-columns: minmax(0, 1fr); }
  .ledger-reading { border-right: 0; border-bottom: var(--rule-hair) solid var(--color-rule); }
  .ledger-metrics { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .ledger-metric { grid-template-columns: minmax(0, 1fr); padding: var(--space-md) var(--space-sm) 0; border: 0; border-right: var(--rule-hair) solid var(--color-rule); }
  .ledger-metric:last-child { border: 0; }
  .ledger-metric:first-child { padding-left: 0; }
  .ledger-metric i { display: none; }
}
@media(max-width: 480px) {
  .ledger-reading, .ledger-pipeline { padding: var(--space-md); }
  .ledger-stage { grid-template-columns: minmax(0, 1fr) minmax(0, .75fr) 2ch; gap: var(--space-xs); }
  .shortlist-ledger .review-item > a { grid-template-columns: auto minmax(0, 1fr) auto; gap: var(--space-xs); padding: var(--space-sm); }
  .shortlist-ledger .review-item i { display: none; }
}
</style>
