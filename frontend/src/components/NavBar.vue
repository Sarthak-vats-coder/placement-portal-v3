<template>
  <nav class="navbar navbar-expand-lg bg-white bg-opacity-75 border shadow-sm rounded-4 position-fixed top-0 start-50 translate-middle-x mt-3 px-4 py-2"
    style="width:95%; max-width:1250px; z-index:1050; backdrop-filter: blur(12px);">
    <div class="container-fluid">
      <RouterLink to="/" class="navbar-brand fw-bold text-primary">
        <i class="bi bi-building-fill me-2"></i>
        Placement Portal
      </RouterLink>

      <button class="btn btn-primary rounded-pill px-4" @click="logout">
        Logout
      </button>
    </div>
  </nav>
</template> 
<script setup>
  import { useRouter } from "vue-router";

  const router = useRouter();

  function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("role");
    router.push("/");
  }

</script>