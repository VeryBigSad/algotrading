import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

const protectedRoutes = ['/dashboard', '/strategies'];
const authRoutes = ['/auth/telegram'];

export function middleware(request: NextRequest) {
  const token = request.cookies.get('access_token')?.value ||
                request.headers.get('authorization')?.split(' ')[1];

  const isProtectedRoute = protectedRoutes.some(route =>
    request.nextUrl.pathname.startsWith(route)
  );

  const isAuthRoute = authRoutes.some(route =>
    request.nextUrl.pathname.startsWith(route)
  );

  if (isProtectedRoute && !token) {
    const localStorageCheck = request.nextUrl.clone();
    localStorageCheck.pathname = '/auth/telegram';
    return NextResponse.redirect(localStorageCheck);
  }

  if (isAuthRoute && token) {
    const dashboard = request.nextUrl.clone();
    dashboard.pathname = '/dashboard';
    return NextResponse.redirect(dashboard);
  }

  return NextResponse.next();
}

export const config = {
  matcher: ['/dashboard/:path*', '/strategies/:path*', '/auth/:path*'],
};
