import { useState, useRef, useEffect } from 'react';
import { useAuth } from '@/lib/auth-context';

export function Header() {
  const { user, logout } = useAuth();
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Close dropdown when clicking outside
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsDropdownOpen(false);
      }
    }

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  // Extract initials from username (first letter of email before @)
  const getInitials = (username: string): string => {
    if (!username) return '?';
    const name = username.split('@')[0];
    return name.substring(0, 2).toUpperCase();
  };

  // Format role for display
  const formatRole = (role: string): string => {
    if (!role) return 'User';
    return role
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  return (
    <header className="h-16 bg-white border-b border-[#e2e8f0] px-8 flex items-center justify-between sticky top-0 z-50 shadow-sm">
      {/* Left Section - Empty for now, can add breadcrumbs or page title later */}
      <div className="flex items-center gap-4">
        {/* Page title or breadcrumbs can go here */}
      </div>

      {/* Right Section - User Profile */}
      <div className="relative" ref={dropdownRef}>
        <button
          onClick={() => setIsDropdownOpen(!isDropdownOpen)}
          className="flex items-center gap-3 px-3 py-2 bg-[#f8fafc] rounded-lg hover:bg-[#f1f5f9] transition-all cursor-pointer"
        >
          {/* User Avatar with Green Gradient */}
          <div className="w-8 h-8 bg-gradient-to-br from-[#10b981] to-[#059669] rounded-full flex items-center justify-center text-white text-sm font-semibold">
            {user ? getInitials(user.username) : '?'}
          </div>

          {/* User Info */}
          <div className="flex flex-col items-start">
            <div className="text-sm font-semibold text-[#1e293b] leading-tight">
              {user?.username || 'Unknown User'}
            </div>
            <div className="text-xs text-[#64748b] leading-tight">
              {user ? formatRole(user.role) : 'User'}
            </div>
          </div>

          {/* Dropdown Arrow */}
          <svg
            className={`w-4 h-4 text-[#64748b] transition-transform ${
              isDropdownOpen ? 'rotate-180' : ''
            }`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M19 9l-7 7-7-7"
            />
          </svg>
        </button>

        {/* Dropdown Menu */}
        {isDropdownOpen && (
          <div className="absolute right-0 mt-2 w-56 bg-white rounded-lg shadow-xl border border-[#e2e8f0] py-2 z-50">
            {/* User Info Section */}
            <div className="px-4 py-3 border-b border-[#e2e8f0]">
              <div className="text-sm font-semibold text-[#1e293b] mb-1">
                {user?.username || 'Unknown User'}
              </div>
              <div className="text-xs text-[#64748b]">
                {user ? formatRole(user.role) : 'User'}
              </div>
            </div>

            {/* Menu Items */}
            <div className="py-1">
              <button
                onClick={() => {
                  setIsDropdownOpen(false);
                  logout();
                }}
                className="w-full px-4 py-2 text-left text-sm text-[#dc2626] hover:bg-[#fee2e2] transition-colors flex items-center gap-2"
              >
                <svg
                  className="w-4 h-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"
                  />
                </svg>
                Sign Out
              </button>
            </div>
          </div>
        )}
      </div>
    </header>
  );
}
