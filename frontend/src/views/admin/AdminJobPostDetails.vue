<template>
    <div>
        <div class="dashboard-page admin-detail">
            <header class="dashboard-heading">
          <div><h1>Job post details</h1></div>
          <RouterLink class="btn btn-outline-primary" to="/admin/jobs">Back to jobs</RouterLink>
        </header>
        <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
        <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>
        <div v-if="loading" class="view-state" role="status">Loading job post details.</div>
        <div v-else-if="loadError" class="view-state" role="alert">
          <p>{{ loadError }}</p>
          <button class="btn btn-outline-primary" @click="fetchJobPostDetails">Try again</button>
        </div>
        <div v-else class="admin-record-stack">
                <DetailsCard title="Job Post Details" :fields="fields" :actions="actions"/>
                <div class="dashboard-section">

                    <div v-if="applications.length">
                        <DataTable title="Applications" :columns="columns" :rows="applications">
                            <template #action="{ row }">
                                <button class="btn btn-sm btn-outline-primary" @click="viewApplication(row)">
                                    <i class="bi bi-eye me-1"></i>
                                    View
                                </button>
                            </template>
                        </DataTable>
                    </div>

                    <div v-else class="text-muted">
                        No applications found.    
                    </div>
                </div>
            </div>
        </div>
          
    </div>
</template>

<script setup>
import "./admin-records.css"

    import {useRoute,useRouter} from "vue-router";
    import { ref, onMounted, computed } from 'vue';
    import api from '../../services/api';
    import DetailsCard from '../../components/DetailsCard.vue';
    import DataTable from '../../components/DataTable.vue';

    const route = useRoute();
    const router = useRouter();
    const viewApplication = (row) => {router.push(`/admin/application/${row.application_id}`);};
    const fields = computed(() => [
        { label: 'Title', value: job_post.value.title, key: 'title' },
        { label: 'Position', value: job_post.value.position, key: 'position' },
        { label: 'Eligibility', value: job_post.value.eligibility, key: 'eligibility' },
        { label: 'Description', value: job_post.value.description, key: 'description',span:12 },
        { label: 'Location', value: job_post.value.location, key: 'location' },
        { label: 'Salary range', value: job_post.value.salary_range, key: 'salary_range' },
        { label: 'Deadline', value: job_post.value.deadline, key: 'deadline' },
        { label: 'Company name', value: job_post.value.company_name, key: 'company_name' },
        { label: 'Active status', value: job_post.value.active_status ? 'Active' : 'Inactive', key: 'active_status' },
        { label: 'Approval status', value: job_post.value.approval_status , key: 'approval_status' },
    ]);
     
    const actions = computed(() => {
        const actions = [];
        if (job_post.value.approval_status === "PENDING") {
            actions.push(
            {label: "Approve",onClick: () => JobPostApproval("APPROVED"),},
            {label: "Reject",onClick: () => JobPostApproval("REJECTED"),}
            );
        }
        else if (job_post.value.approval_status === "APPROVED") {
            if(job_post.value.active_status) {
                actions.push(
                    {label: "Close Job Post",onClick: () => ToggleActiveStatus("DEACTIVATED"),}
                );
            }
            else {
                actions.push(
                    {label: "Open Job Post",onClick: () => ToggleActiveStatus("ACTIVATED"),}
                );
            }
        }
        return actions.map(action => ({ ...action, disabled: saving.value }));
    });

    const job_post = ref({});
    const loading = ref(true);
  const loadError = ref('');
  const actionError = ref('');
  const message = ref('');
  const saving = ref(false);
    const columns = [
        {key:"student_name",label:"Student Name"},
        {key:"job_title",label:"Job Title"},
        {key:"application_date",label:"Application Date"},
        {key:"action",label:"Action"}
    ]
    const applications = ref([]);
    
    async function fetchJobPostDetails() {
    loading.value = true;
    loadError.value = "";
        try {
            const Response = await api.get(`/admin/job/${route.params.id}`);
            job_post.value = Response.data.job_post;
            applications.value = Response.data.applications;
        } 
        catch (error) {loadError.value = error.response?.data?.message || "Unable to load job post details.";} 
        finally {loading.value = false;}
    }

    async function ToggleActiveStatus(status) {
        if (saving.value) return;
        saving.value = true;
        actionError.value = "";
        message.value = "";

        try {
            await api.put(`/admin/job/${route.params.id}`, { active_status: !job_post.value.active_status });
            await fetchJobPostDetails();
            message.value = "Job post status updated.";

        } catch (error) {
      actionError.value = error.response?.data?.message || "Failed to update Job Post status";
    }
        finally {
          saving.value = false;
        }
    }

    async function JobPostApproval(status) {
        if (saving.value) return;
        saving.value = true;
        actionError.value = "";
        message.value = "";

        try {
            await api.put(`/admin/job/${route.params.id}`, { approval_status: status });
            job_post.value.approval_status = status;
            message.value = "Job post status updated.";
        } catch (error) {
      actionError.value = error.response?.data?.message || "Failed to update Job Post status";
    }
        finally {
          saving.value = false;
        }
    }
   
    
    onMounted(() => {
        fetchJobPostDetails();
    });
</script>