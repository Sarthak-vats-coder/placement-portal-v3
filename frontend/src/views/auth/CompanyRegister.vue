<template>
    <div class="container mt-5">
        <div class="row justify-content-center">
            <div class="col-md-5">

                <BaseForm
                    title="Create Company Account"
                    subtitle="Join the Placement Portal to post jobs."
                    icon="bi-building"
                    :fields="fields"
                    :model="company"
                    button-text="Create Account"
                    :busy="busy"
                    :error="errorMessage"
                    @submit="register"
                    :login-link="{text: 'Already have an account? And you are Approved',label: 'Login',to: '/'}"
                />
                

            </div>
        </div>
    </div>
</template>

<script setup>

  import BaseForm from "../../components/BaseForm.vue";
  import { reactive, ref } from "vue";
  import { useRouter } from "vue-router";
  import api from "../../services/api";

  const route = useRouter();
    const busy = ref(false), errorMessage = ref(''), success = ref('');
  const company = reactive({email:"",password:"",name:"",description:"",industry:"",phone_no:"",website:""});
  const fields = [
    {key: "email",label: "Email",type: "email",placeholder: " Email",icon: "bi-envelope"},
    {key: "password",label: "Password",type: "password",placeholder: " Password",icon: "bi-lock"},
    {key: "name",label: "Company Name",placeholder: " Company Name",icon: "bi-building-fill"},
    {key: "description",label: "Description",component: "textarea",placeholder: " Company Description",rows: 4,icon: "bi-card-text"},
    {key: "industry",label: "Industry",placeholder: " Industry",icon: "bi-briefcase"},
    {key: "phone_no",label: "Phone Number",placeholder: " Phone Number",icon: "bi-telephone"},
    {key: "website",label: "Website",placeholder: " Website",icon: "bi-globe"}
  ];
  
  async function register() {
    busy.value=true;errorMessage.value='';
      try {
          await api.post("/auth/register/company", company);
          
          route.push("/");
      }
      catch (error) {errorMessage.value=error.response?.data?.message || "Registration failed. Please try again.";}
        finally {busy.value=false;}
  }
</script>