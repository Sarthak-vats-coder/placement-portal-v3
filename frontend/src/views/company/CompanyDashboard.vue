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
      <div class="metrics-grid">
        <RouterLink v-for="metric in metrics" :key="metric.label" :to="metric.link" class="metric-card">
          <span class="metric-label">{{ metric.label }}</span>
          <strong class="metric-value">{{ metric.value }}</strong>
          <span class="metric-meta">{{ metric.detail }}</span>
        </RouterLink>
      </div>

      <div class="dashboard-grid">
        <section class="dashboard-panel">
          <header class="section-heading">
            <div>
              <h2>Your hiring pipeline</h2>
              <p>{{ applications.length }} applications across your job posts</p>
            </div>
            <RouterLink to="/company/history">All candidates</RouterLink>
          </header>
          <ol class="pipeline">
            <li v-for="stage in pipeline" :key="stage.key" class="pipeline-stage">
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
              <h2>Shortlist</h2>
              <p>Candidates awaiting the next step</p>
            </div>
          </header>
          <ul class="review-list" v-if="shortlistedApplications.length">
            <li v-for="candidate in shortlistedApplications" :key="candidate.id" class="review-item">
              <RouterLink :to="`/company/application/${candidate.id}`">
                <span><strong>{{ candidate.student_name }}</strong><small>{{ candidate.job_title }}</small></span>
                <span class="status-badge status-shortlisted">Shortlisted</span>
              </RouterLink>
            </li>
          </ul>
          <div v-else class="view-state">No shortlisted candidates.</div>
        </section>
      </div>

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
