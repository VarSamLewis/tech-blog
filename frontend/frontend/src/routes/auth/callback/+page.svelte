<script lang="ts">
  import { onMount } from 'svelte';
  import { goto } from '$app/navigation';
  import { page } from '$app/stores';
  import { authService } from '$lib/services/auth';
  import { authStore } from '$lib/stores/auth';

  let loading = true;
  let error: string | null = null;

  onMount(async () => {
    const code = $page.url.searchParams.get('code');
    const errorParam = $page.url.searchParams.get('error');

    // Check for error from Auth0
    if (errorParam) {
      error = $page.url.searchParams.get('error_description') || 'Authentication failed';
      loading = false;
      return;
    }

    // Check if we have a code
    if (!code) {
      error = 'No authorization code received';
      loading = false;
      return;
    }

    try {
      // Exchange code for token
      const redirectUri = `${window.location.origin}/auth/callback`;
      const response = await authService.handleCallback(code, redirectUri);

      // Update auth store
      authStore.setUser(response.user, response.access_token);

      // Redirect to home
      setTimeout(() => {
        goto('/');
      }, 1000);
    } catch (err: any) {
      error = err.message || 'Failed to complete authentication';
      loading = false;
    }
  });
</script>

<svelte:head>
  <title>Authenticating - TechBlog</title>
</svelte:head>

<div class="container mx-auto px-4 py-16">
  <div class="max-w-md mx-auto text-center">
    {#if loading}
      <div class="mb-6">
        <div class="animate-spin rounded-full h-16 w-16 border-b-2 border-primary-600 mx-auto"></div>
      </div>
      <h1 class="text-2xl font-bold text-gray-900 mb-2">Completing Sign In</h1>
      <p class="text-gray-600">Please wait while we authenticate you...</p>
    {:else if error}
      <div class="bg-red-50 border border-red-200 rounded-lg p-6 mb-6">
        <svg class="w-16 h-16 text-red-500 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <h1 class="text-2xl font-bold text-red-900 mb-2">Authentication Failed</h1>
        <p class="text-red-700 mb-4">{error}</p>
        <a href="/" class="btn btn-primary">
          Back to Home
        </a>
      </div>
    {/if}
  </div>
</div>
