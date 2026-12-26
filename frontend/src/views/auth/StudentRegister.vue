<template>
    <div class="container mt-5">

        <div class="row justify-content-center">
            <div class="col-md-5">

                <BaseForm
                    title="Create Student Account"
                    subtitle="Join the Placement Portal to apply for jobs."
                    icon="bi-person-plus"
                    :fields="fields"
                    :model="student"
                    button-text="Create Account"
                    :busy="busy"
                    :error="errorMessage"
                    @submit="register"
                    :login-link="{text: 'Already have an account?',label: 'Login',to: '/'}"
                />

            </div>
        </div>

    </div>
</template>

<script setup>

    import { useRouter } from "vue-router";
    import api from "../../services/api";
    import BaseForm from "../../components/BaseForm.vue";
    import { reactive, ref } from "vue";

    const route = useRouter();
    const busy = ref(false), errorMessage = ref(''), success = ref('');
    const student = reactive({email: "",password: "",name: "",phone_no: ""});
    const fields = [
        {key: "email",label: "Email",type: "email",placeholder: " Email",icon: "bi-envelope"},
        {key: "password",label: "Password",type: "password",placeholder: " Password",icon: "bi-lock"},
        {key: "name",label: "Full Name",placeholder: " Full Name",icon: "bi-person"},
        {key: "phone_no",label: "Phone Number",placeholder: " Phone Number",icon: "bi-telephone"}
    ];

    async function register() {
    busy.value=true;errorMessage.value='';
        try {
            await api.post("/auth/register/student", student);
            
            route.push("/");
        }
        catch (error) {errorMessage.value=error.response?.data?.message || "Registration failed. Please try again.";}
        finally {busy.value=false;}

    }

</script>