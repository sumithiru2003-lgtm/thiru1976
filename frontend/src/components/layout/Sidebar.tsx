import { NavLink } from 'react-router-dom';

export function Sidebar() {
  const navLinks = [
    { to: '/dashboard', label: 'Dashboard', icon: '📊' },
    { to: '/exceptions', label: 'Exceptions', icon: '⚠️' },
    { to: '/stewardship', label: 'Stewardship', icon: '📈' },
  ];

  return (
    <aside className="w-[240px] bg-white border-r border-[#e2e8f0] flex flex-col">
      {/* Logo Section */}
      <div className="h-16 border-b border-[#e2e8f0] px-6 flex items-center gap-3">
        <div className="w-9 h-9 bg-gradient-to-br from-[#2563eb] to-[#1e40af] rounded-lg flex items-center justify-center text-white text-base font-bold">
          CC
        </div>
        <div className="text-base font-bold text-[#1e293b]">
          Cleveland-Cliffs
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 py-6 px-4">
        <div className="space-y-1">
          {navLinks.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-2.5 rounded-lg text-sm font-semibold transition-all ${
                  isActive
                    ? 'bg-[#eff6ff] text-[#2563eb]'
                    : 'text-[#64748b] hover:bg-[#f1f5f9] hover:text-[#1e293b]'
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <span className="text-lg">{link.icon}</span>
                  <span>{link.label}</span>
                  {isActive && (
                    <div className="ml-auto w-1 h-6 bg-[#2563eb] rounded-full" />
                  )}
                </>
              )}
            </NavLink>
          ))}
        </div>
      </nav>

      {/* Footer */}
      <div className="border-t border-[#e2e8f0] px-4 py-4">
        <div className="text-xs text-[#64748b] text-center">
          Version 1.0.0 MVP
        </div>
      </div>
    </aside>
  );
}
