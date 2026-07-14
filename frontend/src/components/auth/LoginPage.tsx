import { useState, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/lib/auth-context';

export function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();
  const { login } = useAuth();

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError('');
    setIsLoading(true);

    try {
      await login(username, password);
      navigate('/dashboard');
    } catch (err) {
      setError('Invalid username or password. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-[#1a2332] to-[#2d3e50]">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-[440px] px-10 py-12">
        {/* Logo Section */}
        <div className="text-center mb-8">
          <div className="w-16 h-16 bg-gradient-to-br from-[#2563eb] to-[#1e40af] rounded-xl mx-auto mb-4 flex items-center justify-center text-white text-[28px] font-bold">
            CC
          </div>
          <div className="text-2xl font-bold text-[#1a2332] mb-2">
            Cleveland-Cliffs
          </div>
          <div className="text-sm text-[#64748b] font-medium">
            Order Hold Enrichment System
          </div>
        </div>

        {/* Welcome Text */}
        <div className="mb-8">
          <div className="text-lg font-semibold text-[#1a2332] mb-2">
            Welcome back
          </div>
          <div className="text-sm text-[#64748b]">
            Sign in to access the order hold enrichment dashboard
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-[#fef2f2] border border-[#fecaca] text-[#dc2626] px-4 py-3 rounded-lg text-sm mb-6">
            {error}
          </div>
        )}

        {/* Login Form */}
        <form onSubmit={handleSubmit}>
          <div className="mb-6">
            <label htmlFor="username" className="block text-sm font-semibold text-[#334155] mb-2">
              Username
            </label>
            <input
              type="text"
              id="username"
              className="w-full px-4 py-3 text-[15px] border-2 border-[#e2e8f0] rounded-lg transition-all focus:outline-none focus:border-[#2563eb] focus:ring-4 focus:ring-[#2563eb]/10 placeholder:text-[#94a3b8]"
              placeholder="Enter your username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>

          <div className="mb-6">
            <label htmlFor="password" className="block text-sm font-semibold text-[#334155] mb-2">
              Password
            </label>
            <input
              type="password"
              id="password"
              className="w-full px-4 py-3 text-[15px] border-2 border-[#e2e8f0] rounded-lg transition-all focus:outline-none focus:border-[#2563eb] focus:ring-4 focus:ring-[#2563eb]/10 placeholder:text-[#94a3b8]"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full py-3.5 px-6 bg-gradient-to-br from-[#2563eb] to-[#1e40af] text-white rounded-lg text-base font-semibold transition-all hover:-translate-y-0.5 hover:shadow-lg hover:shadow-[#2563eb]/40 active:translate-y-0 disabled:opacity-50 disabled:cursor-not-allowed shadow-md shadow-[#2563eb]/30"
          >
            {isLoading ? 'Signing In...' : 'Sign In'}
          </button>
        </form>

        {/* Footer Section */}
        <div className="mt-8 pt-6 border-t border-[#e2e8f0] text-center">
          <div className="text-[13px] text-[#64748b] mb-2">
            For support, contact IT Help Desk
          </div>
          <div className="text-xs text-[#94a3b8] mb-3">
            Version 1.0.0 MVP
          </div>
          <div className="inline-flex items-center gap-1.5 bg-[#f1f5f9] px-3 py-1.5 rounded-md text-xs text-[#475569]">
            <div className="w-3.5 h-3.5 bg-[#10b981] rounded-full" />
            <span>Secure Connection</span>
          </div>
        </div>

        {/* Default Credentials Hint for Development */}
        <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <div className="text-xs font-semibold text-blue-900 mb-2">
            Development Credentials
          </div>
          <div className="text-xs text-blue-700 space-y-1">
            <div>Username: <span className="font-mono">admin@example.com</span></div>
            <div>Password: <span className="font-mono">admin123</span></div>
          </div>
        </div>
      </div>
    </div>
  );
}
