<template>
  <aside class="portal-sidebar">
    <div class="workspace-identity">
      <div class="avatar" aria-hidden="true">{{ user.name?.charAt(0).toUpperCase() || 'P' }}</div>
      <div class="identity-copy"><strong>{{ user.name || 'Workspace' }}</strong><span>{{ roleName }}</span></div>
    </div>
    <button class="mobile-nav-toggle" type="button" :aria-expanded="menuOpen" aria-controls="workspace-nav" @click="menuOpen = !menuOpen">
      <i class="bi bi-list" aria-hidden="true"></i><span>{{ currentLabel }}</span><i class="bi bi-chevron-down" aria-hidden="true"></i>
    </button>
    <nav id="workspace-nav" class="sidebar-nav" :class="{ 'menu-open': menuOpen }" aria-label="Workspace navigation">
      <RouterLink v-for="item in items" :key="item.to" :to="item.to" class="sidebar-link" active-class="is-active" @click="menuOpen = false">
        <i :class="item.icon" aria-hidden="true"></i><span>{{ item.label }}</span>
      </RouterLink>
    </nav>
    <div class="sidebar-footer"><i class="bi bi-mortarboard" aria-hidden="true"></i><span>Campus recruitment</span></div>
  </aside>
</template>
<script setup>
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
const props = defineProps({ user: {type:Object, required:true}, items: {type:Array, default:()=>[]} })
const route = useRoute()
const menuOpen = ref(false)
const currentLabel = computed(() => props.items.find(item => route.path === item.to)?.label || 'Workspace navigation')
const roleName = computed(() => ({ADMIN:'Administrator',STUDENT:'Student',COMPANY:'Recruiter'})[props.user.role] || 'Loading workspace')
</script>
