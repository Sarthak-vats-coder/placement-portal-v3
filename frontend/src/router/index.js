import { createRouter, createWebHistory } from 'vue-router'
import { currentToken, currentRole } from '../services/api'

import Login from '../views/auth/Login.vue'
import CompanyRegister from '../views/auth/CompanyRegister.vue'
import StudentRegister from '../views/auth/StudentRegister.vue'

import AdminLayout from '../layouts/AdminLayout.vue'
import AdminDashboard from '../views/admin/AdminDashboard.vue'
import AdminStudents from '../views/admin/AdminStudents.vue'
import AdminCompanies from '../views/admin/AdminCompanies.vue'
import AdminJobs from '../views/admin/AdminJobs.vue'
import AdminPlacements from '../views/admin/AdminPlacements.vue'
import AdminStudentDetails from '../views/admin/AdminStudentDetails.vue'
import AdminCompanyDetails from '../views/admin/AdminCompanyDetails.vue'
import AdminJobPostDetails from '../views/admin/AdminJobPostDetails.vue'
import AdminSearch from '../views/admin/AdminSearch.vue'
import AdminApplicationDetails from '../views/admin/AdminApplicationDetails.vue'
import AdminPlacementDetails from '../views/admin/AdminPlacementDetails.vue'

import Companylayout from '../layouts/Companylayout.vue'
import CompanyDashboard from '../views/company/CompanyDashboard.vue'
import CreateJobpost from '../views/company/CreateJobpost.vue'
import CompanyJobDetails from '../views/company/CompanyJobDetails.vue'
import CompanyApplicationDetails from '../views/company/CompanyApplicationDetails.vue'
import CompanyHistory from '../views/company/CompanyHistory.vue'

import StudentLayout from '../layouts/StudentLayout.vue'
import StudentDashboard from '../views/student/StudentDashboard.vue'
import StudentProfile from '../views/student/StudentProfile.vue'
import StudentSearch from '../views/student/StudentSearch.vue'
import StudentJobDetails from '../views/student/StudentJobDetails.vue'
import AvailableJobs from '../views/student/AvailableJobs.vue'
import StudentApplicationDetails from '../views/student/StudentApplicationDetails.vue'
import StudentCompanyDetails from '../views/student/StudentCompanyDetails.vue'
import StudentHistory from '../views/student/StudentHistory.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {path: '/',component: Login},
    {path: '/register/company',component: CompanyRegister},
    {path: '/register/student',component: StudentRegister},
    {path: '/student',redirect: '/student/dashboard',component: StudentLayout,meta: { requiresAuth: true, role: 'STUDENT' },
        children:[
            {path: "dashboard",component: StudentDashboard}, 
            {path: "profile",component: StudentProfile},
            {path: "search",component: StudentSearch},
            {path: "job/:id",component: StudentJobDetails},
            {path: "jobs",component: AvailableJobs},
            {path: "company/:id",component: StudentCompanyDetails},
            {path: "history",component: StudentHistory},
            {path: "application/:id",component: StudentApplicationDetails}
        ]
    },
    {path:"/admin",redirect:"/admin/dashboard",component:AdminLayout,meta: { requiresAuth: true, role: 'ADMIN' },
        children:[
            {path:"dashboard",component:AdminDashboard}, 
            {path: "students",component:AdminStudents}, 
            {path: "students/:id",component:AdminStudentDetails}, 
            {path: "companies",component:AdminCompanies}, 
            {path: "jobs",component:AdminJobs}, 
            {path: "placements",component:AdminPlacements}, 
            {path: "company/:id",component:AdminCompanyDetails},
            {path: "job/:id",component:AdminJobPostDetails}, 
            {path: "application/:id",component:AdminApplicationDetails},
            {path: "placement/:id",component:AdminPlacementDetails},
            {path: "search",component:AdminSearch}
        ]
    },
    {path: '/company',redirect: '/company/dashboard',component: Companylayout,meta: { requiresAuth: true, role: 'COMPANY' },
        children:[
            {path:"dashboard",component:CompanyDashboard}, 
            {path: "job/create",component:CreateJobpost},
            {path: "job/:id",component:CompanyJobDetails},
            {path: "application/:id",component:CompanyApplicationDetails},
            {path: "history",component:CompanyHistory}
        ]
    },
    {path: '/:pathMatch(.*)*', redirect: '/'} 
  ]
})

router.beforeEach((to) => {
    const token = currentToken();
    const role = currentRole();

    if (to.meta.requiresAuth) {
        if (!token) {
            return "/";
        }
        if (to.meta.role && to.meta.role !== role) {
            switch (role) {
                case "ADMIN":
                    return "/admin/dashboard";
                case "STUDENT":
                    return "/student/dashboard";
                case "COMPANY":
                    return "/company/dashboard";
                default:
                    return "/";
            }
        }
    }

    if (
        token &&
        ["/", "/register/student", "/register/company"].includes(to.path)
    ) {
        switch (role) {
            case "ADMIN":
                return "/admin/dashboard";
            case "STUDENT":
                return "/student/dashboard";
            case "COMPANY":
                return "/company/dashboard";
        }
    }

    return true;
});

export default router


