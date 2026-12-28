<template>
  <div class="dashboard-page student-opportunities">
    <header class="dashboard-heading">
      <div>
        <h1>Available jobs</h1>
        <p class="dashboard-intro">Discover open campus placement opportunities.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/student/history">My applications</RouterLink>
    </header>

    <div v-if="loading" class="view-state" role="status">Looking for job opportunities.</div>
    <div v-else-if="loadError" class="view-state" role="alert">
      <p>{{ loadError }}</p>
      <button class="btn btn-outline-primary" @click="load">Try again</button>
    </div>

    <template v-else>
      <div class="filter-bar opportunity-filters">
        <label>
          <span>Search jobs</span>
          <input v-model.trim="query" type="search" class="form-control" placeholder="Job title, company or role">
        </label>
        <label>
          <span>Application status</span>
          <select v-model="filter" class="form-select">
            <option value="all">All jobs</option>
            <option value="available">Available to apply</option>
            <option value="applied">Already applied</option>
          </select>
        </label>
        <p role="status">{{ filteredJobs.length }} {{ filteredJobs.length === 1 ? 'job' : 'jobs' }} found</p>
      </div>

      <div v-if="filteredJobs.length" class="opportunity-ledger">
        <article v-for="job in filteredJobs" :key="job.id" class="opportunity-row">
          <div class="opportunity-meta">
            <span>{{ job.company_name }}</span>
            <span class="status-badge" :class="job.has_applied ? 'status-applied' : 'status-active'">{{ job.has_applied ? 'Applied' : 'Open' }}</span>
          </div>
          <div class="opportunity-content">
            <div><h2 class="job-card-title">{{ job.title }}</h2><p class="opportunity-position">{{ job.position }}</p></div>
            <p class="job-card-description">{{ job.description }}</p>
          </div>
          <div class="opportunity-action"><RouterLink class="btn btn-outline-primary" :to="`/student/job/${job.id}`">View opportunity</RouterLink></div>
        </article>
      </div>
      <div v-else class="view-state">
        <p>{{ query || filter !== 'all' ? 'No jobs match your filters.' : 'No open positions are available right now.' }}</p>
        <button v-if="query || filter !== 'all'" class="btn btn-outline-primary" @click="resetFilters">Clear filters</button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '../../services/api'

const jobs = ref([])
const query = ref('')
const filter = ref('all')
const loading = ref(true)
const loadError = ref('')

const filteredJobs = computed(() => jobs.value.filter(job => {
  const searchable = [job.title, job.company_name, job.position, job.description].filter(Boolean).join(' ').toLowerCase()
  const matchesQuery = searchable.includes(query.value.toLowerCase())
  const matchesStatus = filter.value === 'all' ||
    (filter.value === 'available' && !job.has_applied) ||
    (filter.value === 'applied' && job.has_applied)
  return matchesQuery && matchesStatus
}))

function resetFilters() {
  query.value = ''
  filter.value = 'all'
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    jobs.value = (await api.get('/student/jobs')).data.job_posts || []
  } catch {
    loadError.value = 'Unable to load available jobs.'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.opportunity-filters { display:flex; gap:var(--space-md); align-items:flex-end; padding:var(--space-md); background:var(--color-paper-2); border:1px solid var(--color-rule); border-radius:var(--radius-card); margin-bottom:var(--space-lg); }
.opportunity-filters label:first-child { flex:1; min-width:min(100%,12rem); }
.opportunity-filters p { margin:0; align-self:center; color:var(--color-cool); font-family:var(--font-outlier); font-variant-numeric:tabular-nums; font-size:var(--text-sm); }
.opportunity-ledger { display:grid; background:var(--color-paper-2); border:1px solid var(--color-rule); border-radius:var(--radius-card); overflow:clip; }
.opportunity-row { display:grid; grid-template-columns:minmax(0,12rem) minmax(0,1fr) auto; gap:var(--space-lg); align-items:center; padding:var(--space-lg); }
.opportunity-row + .opportunity-row { border-top:1px solid var(--color-rule); }
.opportunity-row:hover { background:var(--color-paper-3); }
.opportunity-meta { display:grid; justify-items:start; gap:var(--space-xs); min-width:0; color:var(--color-ink-2); font-weight:500; font-size:var(--text-sm); }
.opportunity-meta span:first-child { overflow-wrap:anywhere; }
.opportunity-content { min-width:0; }
.job-card-title { color:var(--color-ink); font-size:var(--text-lg); font-weight:500; overflow-wrap:break-word; min-width:0; }
.opportunity-position { color:var(--color-muted); margin:var(--space-2xs) 0 var(--space-xs); font-size:var(--text-sm); }
.job-card-description { color:var(--color-muted); font-size:var(--text-sm); line-height:1.6; margin:0; }
.opportunity-action { justify-self:end; }
@media(max-width:1000px) { .opportunity-row { grid-template-columns:minmax(0,1fr) auto; gap:var(--space-sm); } .opportunity-meta { grid-column:1/-1; display:flex; justify-content:space-between; align-items:center; } }
@media(max-width:600px) { .opportunity-row { grid-template-columns:1fr; padding:var(--space-md); } .opportunity-action { justify-self:start; } .opportunity-filters>label { flex:1 1 100%; } }
</style>
