<template>
  <div class="dashboard-page">
    <header class="dashboard-heading">
      <div>
        <h1>Your placement journey</h1>
        <p class="dashboard-intro">Find opportunities, track applications and prepare for interviews.</p>
      </div>
      <RouterLink class="btn btn-primary" to="/student/jobs">Browse available jobs</RouterLink>
    </header>

    <div v-if="loading" class="view-state" role="status">Loading your applications.</div>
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
              <h2>Application tracker</h2>
              <p>See where each application stands.</p>
            </div>
            <RouterLink to="/student/history">All applications</RouterLink>
          </header>
          <ul class="review-list" v-if="jobs.length">
            <li v-for="job in jobs" :key="job.id" class="review-item">
              <RouterLink :to="`/student/application/${job.id}`">
                <span><strong>{{ job.title }}</strong><small>{{ job.company_name }} / {{ job.position }}</small></span>
                <span class="status-badge" :class="`status-${job.status.toLowerCase()}`">{{ formatStatus(job.status) }}</span>
              </RouterLink>
            </li>
          </ul>
          <div class="view-state" v-else>
            <p>No applications yet.</p>
            <RouterLink class="btn btn-outline-primary" to="/student/jobs">Explore job openings</RouterLink>
          </div>
        </section>

        <section class="dashboard-panel">
          <header class="section-heading">
            <div>
              <h2>Upcoming interviews</h2>
              <p>Prepare for the next step.</p>
            </div>
          </header>
          <ul class="review-list" v-if="interviews.length">
            <li v-for="job in interviews" :key="job.id" class="review-item">
              <RouterLink :to="`/student/application/${job.id}`">
                <span><strong>{{ job.title }}</strong><small>{{ job.company_name }}</small></span>
                <span class="status-badge status-interview_scheduled">View schedule</span>
              </RouterLink>
            </li>
          </ul>
          <div class="view-state" v-else>No interviews scheduled.</div>

          <header class="section-heading">
            <h2>Application progress</h2>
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
      </div>

      <section class="dashboard-section">
        <header class="section-heading">
          <h2>Recruiting companies</h2>
          <RouterLink to="/student/search">Search</RouterLink>
        </header>
        <DataTable title="Companies" :columns="companyColumns" :rows="companies">
          <template #actions="{ row }">
            <RouterLink class="btn btn-sm btn-outline-primary" :to="`/student/company/${row.id}`">View company</RouterLink>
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

const loading = ref(true)
const loadError = ref('')
const jobs = ref([])
const companies = ref([])
const statusLabels = {
  APPLIED: 'Applied',
  SHORTLISTED: 'Shortlisted',
  INTERVIEW_SCHEDULED: 'Interview scheduled',
  SELECTED: 'Selected',
  PLACED: 'Placed',
  REJECTED: 'Rejected',
}

const formatStatus = status => statusLabels[status] || status
const count = status => jobs.value.filter(job => job.status === status).length
const interviews = computed(() => jobs.value.filter(job => job.status === 'INTERVIEW_SCHEDULED'))

const metrics = computed(() => [
  { label: 'Applications', value: jobs.value.length, detail: 'All submitted applications', link: '/student/history' },
  { label: 'Shortlisted', value: count('SHORTLISTED'), detail: 'Awaiting next steps', link: '/student/history' },
  { label: 'Interviews', value: interviews.value.length, detail: 'Scheduled interviews', link: '/student/history' },
  { label: 'Offers secured', value: count('PLACED'), detail: 'Confirmed placements', link: '/student/history' },
])

const pipeline = computed(() => Object.entries(statusLabels).map(([key, label]) => ({
  key,
  label,
  count: count(key),
  share: jobs.value.length ? count(key) * 100 / jobs.value.length : 0,
})))

const companyColumns = [
  { key: 'name', label: 'Company' },
  { key: 'industry', label: 'Industry' },
  { key: 'actions', label: 'Actions' },
]

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const { data } = await api.get('/student/dashboard')
    jobs.value = data.applied_jobs || []
    companies.value = data.active_companies || []
  } catch {
    loadError.value = 'Unable to load your applications.'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>
