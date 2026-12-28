<template>
  <section class="form-panel">
    <header class="form-header"><i v-if="icon" :class="['bi',icon]" aria-hidden="true"></i><h2>{{ title }}</h2><p v-if="subtitle">{{ subtitle }}</p></header>
    <form @submit.prevent="$emit('submit')">
      <div v-for="field in fields" :key="field.key" class="form-field">
        <label :for="`field-${field.key}`">{{ field.label || field.key }}</label>
        <input v-if="field.type === 'file'" :id="`field-${field.key}`" type="file" class="form-control" :accept="field.accept" :required="field.required" @change="field.onChange">
        <textarea v-else-if="field.component === 'textarea'" :id="`field-${field.key}`" v-model="model[field.key]" :rows="field.rows || 3" :placeholder="field.placeholder" :required="field.required" class="form-control"></textarea>
        <input v-else :id="`field-${field.key}`" v-model="model[field.key]" :type="field.type || 'text'" :placeholder="field.placeholder" :autocomplete="field.autocomplete" :required="field.required" :min="field.min" :max="field.max" :step="field.step" class="form-control">
      </div>
      <p v-if="error" class="alert alert-danger" role="alert">{{ error }}</p>
      <button class="btn btn-primary w-100 text-nowrap" type="submit" :disabled="busy">{{ busy ? 'Please wait…' : buttonText }}</button>
      <div v-if="loginLink || registerLinks" class="form-footer">
        <p v-if="loginLink">{{ loginLink.text }} <RouterLink :to="loginLink.to">{{ loginLink.label }}</RouterLink></p>
        <p v-if="registerLinks">{{ registerLinks.text }} <RouterLink :to="registerLinks.studentTo">Student</RouterLink> and <RouterLink :to="registerLinks.companyTo">Company</RouterLink></p>
      </div>
    </form>
  </section>
</template>
<script setup>
defineProps({ title:String, subtitle:String, icon:String, fields:{type:Array,default:()=>[]}, model:{type:Object,required:true}, buttonText:{type:String,default:'Submit'}, loginLink:{type:Object,default:null}, registerLinks:{type:Object,default:null}, busy:Boolean, error:String })
defineEmits(['submit'])
</script>
