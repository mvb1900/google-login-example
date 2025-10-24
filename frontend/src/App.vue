<template>
  <button @click="loginWithGoogle">Đăng nhập với Google</button>
</template>

<script setup>
import { onMounted } from 'vue';
const loginWithGoogle = () => {
  const params = new URLSearchParams({
    client_id: "YOUR_GOOGLE_CLIENT_ID",
    redirect_uri: "YOUR_REDIRECT_URI",
    response_type: "code",
    scope: "openid email profile",
  });
  window.location.href = `https://accounts.google.com/o/oauth2/v2/auth?${params}`;
};

function parseAuthParams() {
  const urlParams = new URLSearchParams(window.location.search);

  // Kiểm tra success/error
  const success = urlParams.get("success") === "true";
  const error = urlParams.get("error");

  if (error) {
    return {
      success: false,
      error: error,
      message: urlParams.get("message") || "Login failed",
    };
  }

  if (!success) {
    return { success: false, error: "Unknown error" };
  }

  // Parse USER INFO
  const user = {
    id: urlParams.get("user_id"),
    email: urlParams.get("email"),
    name:
      urlParams.get("name") ||
      `${urlParams.get("first_name")} ${urlParams.get("last_name")}`.trim(),
    avatar: urlParams.get("avatar"),
    isNew: urlParams.get("new_user") === "true",
  };

  // Parse TOKENS
  const tokens = {
    google: {
      access_token: urlParams.get("google_access_token"),
      refresh_token: urlParams.get("google_refresh_token"),
      expires_in: parseInt(urlParams.get("google_token_expires") || "3600"),
    },
    backend: urlParams.get("backend_token"),
  };

  // Tạo expiry time cho access token
  tokens.google.expires_at = Date.now() + tokens.google.expires_in * 1000;

  return {
    success: true,
    user,
    tokens,
    message: "Login successful",
  };
}

onMounted(() => {
  const authResult = parseAuthParams();
  if (authResult.success) {
    console.log("User Info:", authResult.user);
    console.log("Tokens:", authResult.tokens);
  } else {
    console.error("Authentication Error:", authResult.error, authResult.message);
  }
});
</script>
