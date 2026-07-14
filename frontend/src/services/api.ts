import sharedConfig from '../../../shared_config.json';

interface RequestOptions extends RequestInit {
  headers?: Record<string, string>;
}

class ApiClient {
  private baseUrl: string;
  private basePath: string;

  constructor() {
    // Use VITE_API_URL from env if set, otherwise use proxy
    const envApiUrl = import.meta.env.VITE_API_URL;
    if (envApiUrl) {
      this.baseUrl = envApiUrl;
      this.basePath = sharedConfig.api.base_path;
    } else {
      // Use Vite proxy - requests go to /api which proxies to backend
      this.baseUrl = '';
      this.basePath = sharedConfig.api.base_path;
    }
  }

  private getToken(): string | null {
    return localStorage.getItem(sharedConfig.auth.storage_key);
  }

  private clearToken(): void {
    localStorage.removeItem(sharedConfig.auth.storage_key);
  }

  async request<T>(path: string, options: RequestOptions = {}): Promise<T> {
    const token = this.getToken();
    const headers = new Headers(options.headers);

    // Attach Authorization header if token exists
    if (token) {
      headers.set('Authorization', `${sharedConfig.auth.token_type} ${token}`);
    }

    // Set Content-Type for requests with body
    if (options.body && !headers.has('Content-Type')) {
      headers.set('Content-Type', 'application/json');
    }

    const url = `${this.baseUrl}${this.basePath}${path}`;

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      });

      // Handle 401 Unauthorized - clear token and redirect to login
      if (response.status === 401) {
        this.clearToken();
        window.location.href = '/login';
        throw new Error('Unauthorized');
      }

      // Handle other error responses
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || `Request failed with status ${response.status}`);
      }

      // Handle 204 No Content
      if (response.status === 204) {
        return null as T;
      }

      return response.json() as Promise<T>;
    } catch (error) {
      if (error instanceof Error) {
        throw error;
      }
      throw new Error('Network request failed');
    }
  }

  // Convenience methods
  async get<T>(path: string): Promise<T> {
    return this.request<T>(path, { method: 'GET' });
  }

  async post<T>(path: string, data?: unknown): Promise<T> {
    return this.request<T>(path, {
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  async put<T>(path: string, data?: unknown): Promise<T> {
    return this.request<T>(path, {
      method: 'PUT',
      body: data ? JSON.stringify(data) : undefined,
    });
  }

  async delete<T>(path: string): Promise<T> {
    return this.request<T>(path, { method: 'DELETE' });
  }
}

export const apiClient = new ApiClient();
