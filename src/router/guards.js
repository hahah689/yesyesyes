// Route guards: only require auth for cart, checkout, profile, admin
import { isAuthenticated, getUserInfo } from '../utils/auth';

export function setupGuards(router) {
  router.beforeEach((to, _from, next) => {
    const isAuth = isAuthenticated();
    const user = getUserInfo();

    // PUBLIC: Home, Products, Search, Login, Register - always allow
    const publicPaths = ['/', '/products', '/search', '/login', '/register'];
    if (publicPaths.some((p) => to.path === p || (p !== '/' && to.path.startsWith(p + '/')))) {
      next();
      return;
    }
    // Product detail is public
    if (to.path.match(/^\/products\/\d+$/)) {
      next();
      return;
    }

    // REQUIRE AUTH: Cart, Checkout, Payment, Profile
    const authRequired = ['/cart', '/checkout', '/payment', '/profile'];
    if (authRequired.some((p) => to.path === p || to.path.startsWith(p + '/'))) {
      if (!isAuth) {
        localStorage.setItem('redirect_after_login', to.fullPath);
        next('/login');
        return;
      }
      next();
      return;
    }

    // ADMIN pages
    if (to.path.startsWith('/admin')) {
      // Admin login page is public
      if (to.path === '/admin/login') { next(); return; }
      if (!isAuth) { next('/admin/login'); return; }
      const role = user?.role_name || '';
      if (role !== 'admin' && role !== 'analyst' && role !== 'operator') { next('/login'); return; }
      // operator: dashboard + operator workbench
      if (role === 'operator' && to.path !== '/admin/dashboard' && to.path !== '/admin/operator') { next('/admin/dashboard'); return; }
      // analyst: cannot access products and system management
      if (role === 'analyst' && (to.path === '/admin/products' || to.path === '/admin/admins')) { next('/admin/dashboard'); return; }
      next();
      return;
    }

    // Default: allow
    next();
  });
}
