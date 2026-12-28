<template>
    <div class="dashboard-page">

    <header class="dashboard-heading">
          <div><h1>Company details</h1></div>
          <RouterLink class="btn btn-outline-primary" to="/student/dashboard">Back to overview</RouterLink>
        </header>
        <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
        <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>
        <div v-if="loading" class="view-state" role="status">Loading company details.</div>
        <div v-else-if="loadError" class="view-state" role="alert">
          <p>{{ loadError }}</p>
          <button class="btn btn-outline-primary" @click="load">Try again</button>
        </div>
        <div v-else class="company-record">
      <DetailsCard title="Company Details" :fields="fields" />
      <div class="dashboard-section company-opportunities">
       
        <div v-if="jobPosts.length">
            <DataTable title="Job Posts" :columns="columns" :rows="jobPosts">
              <template #actions="{ row }">
                  <button class="btn btn-sm btn-outline-primary" @click="viewJob(row)">
                      <i class="bi bi-eye me-1"></i>
                      View
                  </button>
              </template>
            </DataTable>
        </div>
        <div v-else class="text-muted">
            No job posts found.
        </div>
        
      </div>
    </div>

  </div>
  
</template>

<script setup>

  import {useRoute, useRouter} from "vue-router";
  import { ref, onMounted, computed } from 'vue';
  import api from '../../services/api';
  import DetailsCard from '../../components/DetailsCard.vue';
  import DataTable from '../../components/DataTable.vue';

  const route = useRoute();
  const router = useRouter();
  const fields = computed(() => [
      { label: 'Name', value: company.value.name, key: 'name' },
      { label: 'Website', value: company.value.website, key: 'website' },
      { label: 'Industry', value: company.value.industry, key: 'industry' },
            { label: 'Description', value: company.value.description, key: 'description',span:12 },

      { label: 'Email', value: company.value.email, key: 'email' },
      { label: 'Phone Number', value: company.value.phone_no, key: 'phone_no' },
      
  ]);


  const company = ref({});
  const loading = ref(true);
  const loadError = ref('');
  const actionError = ref('');
  const message = ref('');
  const columns = [
    {key:"title",label:"Title"},
    {key:"position",label:"Position"},
    {key:"actions",label:"Actions"}
  ];
  const jobPosts = ref([]);
const viewJob = (job) => {router.push(`/student/job/${job.id}`);};
  
  async function load() {
    loading.value = true;
    loadError.value = "";
    try {
      const Response = await api.get(`/student/company/${route.params.id}`);
        company.value = Response.data.company;
        jobPosts.value = Response.data.job_posts;
      } 
    catch (error) {loadError.value = error.response?.data?.message || "Unable to load company details.";} 
    finally {loading.value = false;}
  }
onMounted(load);


</script>
<style scoped>
.company-record { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.15fr); gap:var(--space-lg); align-items:start; }
.company-opportunities { min-width:0; }
.company-opportunities .text-muted { border:1px solid var(--color-rule); padding:var(--space-lg); border-radius:var(--radius-card); }
@media(max-width:1150px) { .company-record { grid-template-columns:1fr; } }
</style>
