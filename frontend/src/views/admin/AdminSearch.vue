<template>
  <div class="dashboard-page admin-search">
    <header class="dashboard-heading">
      <div>
        <h1>Search portal</h1>
        <p class="dashboard-intro">Find registered students and companies by their name or email.</p>
      </div>
      <RouterLink class="btn btn-outline-primary" to="/admin/dashboard">Back to overview</RouterLink>
    </header>
    <form class="filter-bar admin-search-band" @submit.prevent="search">
      <label>
        <span>Name or email</span>
        <input v-model.trim="query" type="search" class="form-control" placeholder="Name or email address" required>
      </label>
      <button type="submit" class="btn btn-primary" :disabled="loading || !query">Search</button>
    </form>

    <div v-if="loading" class="view-state" role="status">Searching portal records.</div>
    <div v-else-if="error" class="view-state" role="alert">{{ error }}</div>
    <template v-else-if="searched">
      <div class="dashboard-section">
        <DataTable title="Students" :columns="studentColumns" :rows="students">
          <template #is_blacklisted="{ row }">
            <span class="badge" :class="row.is_blacklisted ? 'bg-danger' : 'bg-success'">{{ row.is_blacklisted ? 'Blacklisted' : 'Active' }}</span>
          </template>
          <template #actions="{ row }">
            <RouterLink class="btn btn-sm btn-outline-primary" :to="`/admin/students/${row.id}`">View</RouterLink>
          </template>
        </DataTable>
      </div>
      <div class="dashboard-section">
        <DataTable title="Companies" :columns="companyColumns" :rows="companies">
          <template #approval_status="{ row }">
            <span class="status-badge" :class="`status-${row.approval_status.toLowerCase()}`">{{ row.approval_status.charAt(0) + row.approval_status.slice(1).toLowerCase() }}</span>
          </template>
          <template #is_blacklisted="{ row }">
            <span class="badge" :class="row.is_blacklisted ? 'bg-danger' : 'bg-success'">{{ row.is_blacklisted ? 'Blacklisted' : 'Active' }}</span>
          </template>
          <template #actions="{ row }">
            <RouterLink class="btn btn-sm btn-outline-primary" :to="`/admin/company/${row.id}`">View</RouterLink>
          </template>
        </DataTable>
      </div>
    </template>
    <div v-else class="view-state">Enter a name or email address to start.</div>
  </div>
</template>

<script setup>
import "./admin-records.css"
import { ref } from 'vue'
import api from '../../services/api'
import DataTable from '../../components/DataTable.vue'

const query = ref('')
const students = ref([])
const companies = ref([])
const loading = ref(false)
const searched = ref(false)
const error = ref('')
const studentColumns = [
  { key: 'name', label: 'Student' },
  { key: 'email', label: 'Email' },
  { key: 'is_blacklisted', label: 'Status' },
  { key: 'actions', label: 'Actions' },
]
const companyColumns = [
  { key: 'name', label: 'Company' },
  { key: 'email', label: 'Email' },
  { key: 'approval_status', label: 'Approval' },
  { key: 'is_blacklisted', label: 'Account status' },
  { key: 'actions', label: 'Actions' },
]

async function search() {
  if (loading.value || !query.value) return
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get('/admin/search', { params: { query: query.value } })
    students.value = data.students || []
    companies.value = data.companies || []
    searched.value = true
  } catch {
    error.value = 'Unable to search portal records. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>
