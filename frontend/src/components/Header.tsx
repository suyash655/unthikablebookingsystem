"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import { cn } from "@/lib/cn";
import Button from "./ui/Button";
import ThemeToggle from "./ui/ThemeToggle";
import { useAuth } from "@/hooks/useAuth";

const NAV_LINKS = [
  { href: "/", label: "Home" },
  { href: "/events", label: "Events" },
  { href: "/live", label: "Live" },
  { href: "/account", label: "Account", authRequired: true },
];

export default function Header() {
  const pathname = usePathname();
  const { user, logout } = useAuth();

  return (
    <motion.header 
      className="sticky top-0 z-50 bg-white/95 backdrop-blur-xl border-b border-gray-200 shadow-sm"
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
    >
      <div className="flex items-center justify-between px-6 h-16">
        {/* wordmark with glow */}
        <Link
          href="/"
          className="text-xl font-bold lowercase text-gray-900 hover:text-[#E8A33B] transition-all duration-300 relative group"
        >
          <span className="relative z-10">seatline</span>
          <span className="absolute inset-0 bg-[#E8A33B]/20 blur-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300"></span>
        </Link>

        {/* nav */}
        <nav className="flex items-center gap-8">
          {NAV_LINKS.map(({ href, label, authRequired }) => {
            if (authRequired && !user) return null;
            const isActive = pathname === href || (href !== "/" && pathname.startsWith(href));
            
            return (
              <Link
                key={href}
                href={href}
                className="relative group"
              >
                <motion.span
                  className={cn(
                    "relative px-4 py-2 text-sm font-semibold transition-colors duration-300",
                    isActive ? "text-[#E8A33B]" : "text-gray-700 hover:text-gray-900"
                  )}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  {label}
                  {isActive && (
                    <motion.div
                      layoutId="activeNav"
                      className="absolute -bottom-1 left-0 right-0 h-0.5 bg-[#E8A33B] rounded-full"
                      transition={{ type: "spring", stiffness: 380, damping: 30 }}
                    />
                  )}
                </motion.span>
              </Link>
            );
          })}
        </nav>

        {/* actions */}
        <div className="flex items-center gap-4">
          <ThemeToggle />
          
          {user ? (
            <div className="flex items-center gap-4">
              <motion.div
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                className="flex items-center gap-2 px-4 py-2 bg-gray-100 rounded-lg"
              >
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-sm font-medium text-gray-800">
                  {user.name}
                </span>
              </motion.div>
              <Button variant="outline" onClick={logout} className="text-sm">
                Sign out
              </Button>
            </div>
          ) : (
            <Link href="/sign-in">
              <Button variant="primary" arrow>
                Sign in
              </Button>
            </Link>
          )}
        </div>
      </div>
    </motion.header>
  );
}