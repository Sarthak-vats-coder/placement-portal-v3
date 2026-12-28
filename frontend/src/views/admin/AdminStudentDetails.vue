<template>
<div>
    <div class="dashboard-page admin-detail">

        <header class="dashboard-heading">
          <div><h1>Student details</h1></div>
          <RouterLink class="btn btn-outline-primary" to="/admin/students">Back to students</RouterLink>
        </header>
        <p v-if="message" class="alert alert-success" role="status">{{ message }}</p>
        <p v-if="actionError" class="alert alert-danger" role="alert">{{ actionError }}</p>
        <div v-if="loading" class="view-state" role="status">Loading student details.</div>
        <div v-else-if="loadError" class="view-state" role="alert">
          <p>{{ loadError }}</p>
          <button class="btn btn-outline-primary" @click="load">Try again</button>
        </div>
        <div v-else class="admin-record-stack">
            <DetailsCard title="Student information" :fields="fields" :actions="actions"/>

            <div class="dashboard-section">
                <div v-if="applications.length">

                    <DataTable title="Applications" :columns="columns" :rows="applications">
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

    import {useRoute, useRouter} from "vue-router";
    import { ref, onMounted, computed } from 'vue';
    import api from '../../services/api';
    import DetailsCard from '../../components/DetailsCard.vue';
    import DataTable from '../../components/DataTable.vue';

    const route = useRoute();
    const router = useRouter();
    const viewApplication = (row) => {router.push(`/admin/application/${row.application_id}`);};
    const fields = computed(() => [
        { label: 'Name', value: student.value.name, key: 'name' },
        { label: 'Email', value: student.value.email, key: 'email' },
        { label: 'Phone Number', value: student.value.phone_no, key: 'phone_no' },
        { label: 'Department', value: student.value.department, key: 'department' },
        { label: 'CGPA', value: student.value.cgpa, key: 'cgpa' },
        { label: 'Skills', value: student.value.skills , key: 'skills' },
        {label: 'Experience', value: student.value.experience, key: 'experience'},
        { label: 'Blacklisted', value: student.value.is_blacklisted ? 'Yes' : 'No', key: 'is_blacklisted' },
    ].filter(field => field.value )
    )
    const actions = computed(() => [
        {label: student.value.is_blacklisted ? "Unblacklist" : "Blacklist", onClick: toggleBlacklist, disabled: saving.value},
        {label: "View Resume", onClick: viewResume, disabled: !student.value.resume}
    ]);
    const student = ref({});
    const loading = ref(true);
  const loadError = ref('');
  const actionError = ref('');
  const message = ref('');
  const saving = ref(false);
    const columns = [
        {key:"company_name",label:"Company Name"},
        {key:"job_title",label:"Job Title"},
        {key:"status",label:"Status"},
        {key:"application_date",label:"Application Date"},
        {key:"action",label:"Action"}
    ];
    const applications = ref([]);

    async function load() {
    loading.value = true;
    loadError.value = "";
        try {
            const Response = await api.get(`/admin/student/${route.params.id}`);
            student.value = Response.data.student;
            applications.value = Response.data.applications;
        } 
        catch (error) {loadError.value = error.response?.data?.message || "Unable to load student details.";} 
        finally {loading.value = false;}
    }
onMounted(load);

    async function viewResume() {
        try {
            const response = await api.get(`/admin/resume/${student.value.id}`, {responseType: "blob",});
            const url = URL.createObjectURL(response.data);
            window.open(url, "_blank", "noopener,noreferrer");
        setTimeout(() => URL.revokeObjectURL(url), 60000);
        } catch (err) {
      actionError.value = err.response?.data?.message || "Unable to complete the request.";
    }
    }

    async function toggleBlacklist() {
        if (saving.value) return;
        saving.value = true;
        actionError.value = "";
        message.value = "";

        try {
            await api.put(`/admin/student/${route.params.id}`,{is_blacklisted: !student.value.is_blacklisted});
            student.value.is_blacklisted = !student.value.is_blacklisted;
          message.value = student.value.is_blacklisted ? "Student blacklisted." : "Student restored.";
        }
        catch (error) {
      actionError.value = error.response?.data?.message || "Unable to complete the request.";
    }
        finally {
          saving.value = false;
        }
    }
    
</script>