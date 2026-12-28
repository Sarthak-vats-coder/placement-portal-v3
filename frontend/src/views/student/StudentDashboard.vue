<template>
  <div class="dashboard-page student-dashboard">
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
      <section class="student-overview" aria-label="Application summary">
        <RouterLink v-for="(metric, index) in metrics" :key="metric.label" :to="metric.link" class="student-metric" :class="{ 'student-metric-lead': index === 0 }">
          <div class="student-metric-heading"><span>{{ metric.label }}</span><i class="bi bi-arrow-up-right" aria-hidden="true"></i></div>
          <strong class="student-metric-value">{{ metric.value }}</strong>
          <span class="student-metric-detail">{{ metric.detail }}</span>
        </RouterLink>
      </section>

      <div class="student-workbench">
        <section class="student-records" aria-labelledby="tracker-title">
          <header class="student-panel-heading">
            <div><h2 id="tracker-title">Application tracker</h2><p>See where each application stands.</p></div>
            <RouterLink class="btn btn-sm btn-outline-primary" to="/student/history">All applications</RouterLink>
          </header>
          <div v-if="jobs.length" class="student-ledger-heading"><span>Opportunity</span><span>Status</span></div>
          <ul class="student-ledger" v-if="jobs.length">
            <li v-for="job in jobs" :key="job.id">
              <RouterLink :to="`/student/application/${job.id}`">
                <span class="student-ledger-title"><strong>{{ job.title }}</strong><small>{{ job.company_name }} / {{ job.position }}</small></span>
                <span class="student-ledger-state"><span class="status-badge" :class="`status-${job.status.toLowerCase()}`">{{ formatStatus(job.status) }}</span><i class="bi bi-chevron-right" aria-hidden="true"></i></span>
              </RouterLink>
            </li>
          </ul>
          <div class="student-empty" v-else>
            <p>No applications yet.</p>
            <RouterLink class="btn btn-outline-primary" to="/student/jobs">Explore job openings</RouterLink>
          </div>
        </section>

        <aside class="student-next" aria-label="Interviews and progress">
          <section class="student-interviews" aria-labelledby="interviews-title">
            <header class="student-panel-heading">
              <div><h2 id="interviews-title">Upcoming interviews</h2><p>Prepare for the next step.</p></div>
              <i class="bi bi-calendar-event" aria-hidden="true"></i>
            </header>
            <ul class="student-interview-list" v-if="interviews.length">
              <li v-for="job in interviews" :key="job.id">
                <RouterLink :to="`/student/application/${job.id}`">
                  <span><small>{{ job.company_name }}</small><strong>{{ job.title }}</strong></span>
                  <span class="status-badge status-interview_scheduled">View schedule</span>
                </RouterLink>
              </li>
            </ul>
            <div class="student-empty" v-else>No interviews scheduled.</div>
          </section>

          <section class="student-progress" aria-labelledby="progress-title">
            <header class="student-panel-heading"><h2 id="progress-title">Application progress</h2></header>
            <ol class="student-distribution">
              <li v-for="stage in pipeline" :key="stage.key" :class="`student-stage-${stage.key.toLowerCase()}`">
                <span>{{ stage.label }}</span>
                <div class="student-track" aria-hidden="true"><div class="student-bar" :style="{ width: stage.share + '%' }"></div></div>
                <strong>{{ stage.count }}</strong>
              </li>
            </ol>
          </section>
        </aside>
      </div>

      <section class="dashboard-section student-companies">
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


<style scoped>
.student-overview { display:grid; grid-template-columns:minmax(0,1.2fr) repeat(3,minmax(0,1fr)); border:1px solid var(--color-rule); background:var(--color-paper-2); border-radius:var(--radius-card); overflow:clip; margin-bottom:var(--space-lg); }
.student-metric { display:flex; flex-direction:column; gap:var(--space-xs); min-width:0; border-right:1px solid var(--color-rule); padding:var(--space-lg); color:var(--color-ink); text-decoration:none; }
.student-metric:last-child { border-right:0; }
.student-metric:hover, .student-metric:focus-visible { background:var(--color-paper-3); }
.student-metric:active { background:var(--color-paper); }
.student-metric-heading { display:flex; align-items:center; justify-content:space-between; gap:var(--space-xs); color:var(--color-muted); font-size:var(--text-sm); }
.student-metric-heading i { color:var(--color-muted); }
.student-metric-value { font-family:var(--font-outlier); font-variant-numeric:tabular-nums; font-size:clamp(1.9rem,3vw,2.8rem); line-height:1.1; font-weight:500; color:var(--color-cool); }
.student-metric-lead .student-metric-value { color:var(--color-ink); }
.student-metric-detail { color:var(--color-muted); font-size:var(--text-xs); }
.student-workbench { display:grid; grid-template-columns:minmax(0,1.55fr) minmax(0,1fr); border:1px solid var(--color-rule); background:var(--color-rule); gap:1px; overflow:clip; border-radius:var(--radius-card); margin-bottom:var(--space-lg); }
.student-records, .student-next, .student-interviews, .student-progress { min-width:0; background:var(--color-paper-2); }
.student-next { display:flex; flex-direction:column; }
.student-interviews { border-bottom:1px solid var(--color-rule); }
.student-panel-heading { display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:var(--space-sm); padding:var(--space-md) var(--space-lg); border-bottom:1px solid var(--color-rule); }
.student-panel-heading h2 { font-size:var(--text-lg); margin:0; font-weight:500; overflow-wrap:break-word; min-width:0; }
.student-panel-heading p { color:var(--color-muted); font-size:var(--text-sm); margin:var(--space-2xs) 0 0; }
.student-panel-heading > i { font-size:var(--text-lg); color:var(--color-accent); }
.student-ledger-heading { display:grid; grid-template-columns:minmax(0,1fr) auto; gap:var(--space-md); background:var(--color-paper-3); padding:var(--space-xs) var(--space-lg); color:var(--color-muted); font-size:var(--text-xs); }
.student-ledger, .student-interview-list, .student-distribution { list-style:none; padding:0; margin:0; }
.student-ledger li + li { border-top:1px solid var(--color-rule); }
.student-ledger li a { display:grid; grid-template-columns:minmax(0,1fr) auto; align-items:center; gap:var(--space-md); padding:var(--space-md) var(--space-lg); text-decoration:none; color:var(--color-ink); }
.student-ledger li a:hover, .student-ledger li a:active { background:var(--color-paper-3); }
.student-ledger-title { min-width:0; }
.student-ledger-title strong, .student-interview-list strong { display:block; color:var(--color-ink); font-weight:500; overflow-wrap:anywhere; }
.student-ledger-title small, .student-interview-list small { display:block; margin-top:var(--space-2xs); color:var(--color-muted); font-size:var(--text-xs); overflow-wrap:anywhere; }
.student-ledger-state { display:flex; align-items:center; gap:var(--space-sm); }
.student-ledger-state i { color:var(--color-muted); }
.student-interview-list li + li { border-top:1px solid var(--color-rule); }
.student-interview-list li a { display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:var(--space-sm); color:var(--color-ink); text-decoration:none; padding:var(--space-md) var(--space-lg); border-inline-start:2px solid var(--color-accent); }
.student-interview-list li a:hover, .student-interview-list li a:active { background:var(--color-paper-3); }
.student-interview-list strong { font-size:var(--text-md); }
.student-progress { flex:1; }
.student-distribution { padding:var(--space-md) var(--space-lg); display:grid; gap:var(--space-sm); }
.student-distribution li { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,.8fr) minmax(1.4rem,auto); gap:var(--space-xs); align-items:center; color:var(--color-ink-2); font-size:var(--text-sm); }
.student-distribution strong { text-align:right; font-family:var(--font-outlier); font-variant-numeric:tabular-nums; color:var(--color-cool); font-weight:500; }
.student-track { height:6px; background:var(--color-paper-3); overflow:clip; border-radius:var(--radius-pill); }
.student-bar { height:100%; background:var(--color-cool); }
.student-stage-placed .student-bar { background:var(--color-ok); }
.student-stage-rejected .student-bar { background:var(--color-bad); }
.student-empty { padding:var(--space-lg); color:var(--color-muted); display:grid; gap:var(--space-sm); justify-items:start; }
@media(max-width:1000px) {
  .student-workbench { grid-template-columns:1fr; }
  .student-overview { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .student-metric:nth-child(2) { border-right:0; }
  .student-metric:nth-child(-n+2) { border-bottom:1px solid var(--color-rule); }
}
@media(max-width:600px) {
  .student-metric, .student-panel-heading, .student-ledger li a, .student-interview-list li a, .student-ledger-heading, .student-distribution { padding:var(--space-sm); }
  .student-ledger-state { flex-wrap:wrap; justify-content:flex-end; }
  .student-ledger-state i { display:none; }
  .student-distribution li { grid-template-columns:minmax(0,1fr) minmax(0,.7fr) auto; }
}
</style>
