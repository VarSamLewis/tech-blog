<script lang="ts">
	import { onMount } from 'svelte';
	import { authStore } from '$lib/stores/auth';
	import Header from '$lib/components/common/Header.svelte';
	import Footer from '$lib/components/common/Footer.svelte';
	import '../app.css';

	let { children } = $props();

	onMount(() => {
		// Initialize auth store on app load
		authStore.init();
	});
</script>

<svelte:head>
	<title>TechBlog - Interactive Technical Blog Platform</title>
	<meta name="description" content="An interactive technical blog where you can read and execute code" />
</svelte:head>

<div class="min-h-screen flex flex-col">
	<Header />

	<main class="flex-1">
		{@render children()}
	</main>

	<Footer />
</div>
