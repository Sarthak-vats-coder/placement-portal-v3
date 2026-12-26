<template>
  <div class="dashboard-page">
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
      <div class="filter-bar">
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

      <div v-if="filteredJobs.length" class="job-list">
        <article v-for="job in filteredJobs" :key="job.id" class="job-card">
          <div class="job-card-meta">
            <span>{{ job.company_name }}</span>
            <span class="status-badge" :class="job.has_applied ? 'status-applied' : 'status-active'">{{ job.has_applied ? 'Applied' : 'Open' }}</span>
          </div>
          <h2 class="job-card-title">{{ job.title }}</h2>
          <p>{{ job.position }}</p>
          <p class="job-card-description">{{ job.description }}</p>
          <RouterLink class="btn btn-outline-primary" :to="`/student/job/${job.id}`">View opportunity</RouterLink>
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
