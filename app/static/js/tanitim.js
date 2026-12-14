// Tanıtım sayfası: panelde oturumu açık olan kullanıcıyı doğrudan panele götürür (token yalnızca bu sekmede tutulur).
try {
  if (sessionStorage.getItem('fistik_token')) location.replace('/panel');
} catch { /* depolama kapalı: tanıtım sayfası gösterilir */ }
