<template>
    <div class="dashboard-page admin-detail">

    <header class="dashboard-heading">
          <div><h1>Company details</h1></div>
          <RouterLink class="btn btn-outline-primary" to="/admin/companies">Back to companies</RouterLink>
        </header>
        <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
        <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>
        <div v-if="loading" class="view-state" role="status">Loading company details.</div>
        <div v-else-if="loadError" class="view-state" role="alert">
          <p>{{ loadError }}</p>
          <button class="btn btn-outline-primary" @click="load">Try again</button>
        </div>
        <div v-else class="admin-record-stack">
      <DetailsCard title="Company Details" :fields="fields" :actions="actions"/>
      <div class="dashboard-section">
       
        <div v-if="jobPosts.length">
            <DataTable title="Job Posts" :columns="columns" :rows="jobPosts">
              <template #active_status="{ row }">
                <span v-if="row.active_status" class="badge bg-success">
                    Active
                </span>
                <span v-else class="badge bg-warning">
                    Closed
                </span>
              </template>

              <template #approval_status="{ row }">
                  <span v-if="row.approval_status === 'APPROVED'" class="badge bg-success">
                      Approved
                  </span>
                  <span v-else-if="row.approval_status === 'PENDING'" class="badge bg-warning">
                      Pending
                  </span>
                  <span v-else class="badge bg-danger">
                      Rejected
                  </span>
              </template>
              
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
import "./admin-records.css"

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
      { label: 'Description', value: company.value.description, key: 'description',span:12},
      { label: 'Email', value: company.value.email, key: 'email' },
      { label: 'Phone Number', value: company.value.phone_no, key: 'phone_no' },
      { label: 'Approved', value: company.value.approval_status, key: 'approval_status' },
      { label: 'Blacklisted', value: company.value.is_blacklisted ? 'Yes' : 'No', key: 'is_blacklisted' },
  ]);

  const actions = computed(() => {
    const actions = [];
    if (company.value.approval_status === "PENDING") {
      actions.push(
        {label: "Approve",onClick: () => companyApproval("APPROVED"),},
        {label: "Reject",onClick: () => companyApproval("REJECTED"),}
      );
    }
    actions.push({label: company.value.is_blacklisted ? "Unblacklist" : "Blacklist", onClick: toggleBlacklist});
    return actions.map(action => ({ ...action, disabled: saving.value }));
  });

  const company = ref({});
  const loading = ref(true);
  const loadError = ref('');
  const actionError = ref('');
  const message = ref('');
  const saving = ref(false);
  const columns = [
    {key:"title",label:"Title"},
    {key:"position",label:"Position"},
    {key:"active_status",label:"Status"},
    {key:"approval_status",label:"Approval Status"},
    {key:"actions",label:"Actions"}
  ];
  const jobPosts = ref([]);
  const viewJob = (job) => {router.push(`/admin/job/${job.id}`);};
  
  async function load() {
    loading.value = true;
    loadError.value = "";
    try {
      const Response = await api.get(`/admin/company/${route.params.id}`);
        company.value = Response.data.company;
        jobPosts.value = Response.data.job_posts;
      } 
    catch (error) {loadError.value = error.response?.data?.message || "Unable to load company details.";} 
    finally {loading.value = false;}
  }
onMounted(load);



  async function toggleBlacklist() {
        if (saving.value) return;
        saving.value = true;
        actionError.value = "";
        message.value = "";

      try {
          await api.put(`/admin/company/${route.params.id}`, {is_blacklisted: !company.value.is_blacklisted});
          company.value.is_blacklisted = !company.value.is_blacklisted;
          message.value = company.value.is_blacklisted ? "Company blacklisted." : "Company restored.";
        }
      catch (error) {
      actionError.value = error.response?.data?.message || "Unable to complete the request.";
    }
        finally {
          saving.value = false;
        }
  }

  async function companyApproval(status) {
        if (saving.value) return;
        saving.value = true;
        actionError.value = "";
        message.value = "";

      try {
          await api.put(`/admin/company/${route.params.id}`, {approval_status: status}); 
          company.value.approval_status = status;
          message.value = status === "APPROVED" ? "Company approved." : "Company rejected.";
        } 
        catch (error) {
      actionError.value = error.response?.data?.message || "Unable to complete the request.";
    }
        finally {
          saving.value = false;
        }
  }

</script>