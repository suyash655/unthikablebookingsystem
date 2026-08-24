"use client";
import { useState } from "react";
import { motion } from "framer-motion";
import { useRouter } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";
import Button from "@/components/ui/Button";
import WindowBar from "@/components/ui/WindowBar";

export default function SignInPage() {
  const router = useRouter();
  const { login, register, loading } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [formData, setFormData] = useState({
    email: "",
    password: "",
    name: "",
  });
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    try {
      if (mode === "login") {
        await login(formData.email, formData.password);
      } else {
        await register(formData.name, formData.email, formData.password);
      }
      router.push("/events");
    } catch (err: any) {
      setError(err.body?.error?.message || "Authentication failed");
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData(prev => ({
      ...prev,
      [e.target.name]: e.target.value,
    }));
  };

  return (
    <div className="min-h-screen flex items-center justify-center px-6 py-16">
      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
        className="w-full max-w-md"
      >
        <div className="bg-[var(--panel)] border border-[var(--line)] rounded-[2px] shadow-[var(--shadow-node)] overflow-hidden">
          <WindowBar breadcrumb="AUTH / SIGN IN" />
          
          <div className="p-6">
            <div className="text-center mb-6">
              <h1 className="text-2xl font-bold text-[var(--ink)] mb-2">
                {mode === "login" ? "Sign in" : "Create account"}
              </h1>
              <p className="text-[var(--ink-soft)] text-sm">
                {mode === "login" 
                  ? "Access your bookings and holds" 
                  : "Join seatline for zero-oversell booking"
                }
              </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              {mode === "register" && (
                <div>
                  <label className="mono text-xs text-[var(--ink-soft)] block mb-2">
                    FULL NAME
                  </label>
                  <input
                    type="text"
                    name="name"
                    value={formData.name}
                    onChange={handleChange}
                    required
                    className="w-full px-3 py-2 bg-[var(--panel)] border border-[var(--line)] rounded-[2px] text-[var(--ink)] focus:border-[var(--ink)] focus:outline-none transition-colors"
                  />
                </div>
              )}

              <div>
                <label className="mono text-xs text-[var(--ink-soft)] block mb-2">
                  EMAIL
                </label>
                <input
                  type="email"
                  name="email"
                  value={formData.email}
                  onChange={handleChange}
                  required
                  className="w-full px-3 py-2 bg-[var(--panel)] border border-[var(--line)] rounded-[2px] text-[var(--ink)] focus:border-[var(--ink)] focus:outline-none transition-colors"
                />
              </div>

              <div>
                <label className="mono text-xs text-[var(--ink-soft)] block mb-2">
                  PASSWORD
                </label>
                <input
                  type="password"
                  name="password"
                  value={formData.password}
                  onChange={handleChange}
                  required
                  minLength={8}
                  className="w-full px-3 py-2 bg-[var(--panel)] border border-[var(--line)] rounded-[2px] text-[var(--ink)] focus:border-[var(--ink)] focus:outline-none transition-colors"
                />
              </div>

              {error && (
                <div className="bg-[var(--note-violet)] border border-[var(--line)] rounded-[2px] p-3">
                  <p className="text-[var(--ink)] text-sm">{error}</p>
                </div>
              )}

              <Button
                type="submit"
                variant="primary"
                disabled={loading}
                className="w-full justify-center"
              >
                {loading 
                  ? "Please wait..." 
                  : mode === "login" 
                    ? "Sign in" 
                    : "Create account"
                }
              </Button>
            </form>

            <div className="text-center mt-6 pt-6 border-t border-[var(--line)]">
              <button
                onClick={() => {
                  setMode(mode === "login" ? "register" : "login");
                  setError("");
                }}
                className="text-[var(--ink-soft)] hover:text-[var(--ink)] text-sm transition-colors"
              >
                {mode === "login" 
                  ? "Need an account? Sign up" 
                  : "Already have an account? Sign in"
                }
              </button>
            </div>

            {/* Demo accounts info */}
            <div className="mt-6 pt-6 border-t border-[var(--line)]">
              <div className="mono text-xs text-[var(--ink-soft)] mb-2">DEMO ACCOUNTS (password: secret)</div>
              <div className="space-y-1 text-xs text-[var(--ink-soft)]">
                <div>alice@example.com — Customer</div>
                <div>organiser@seatline.dev — Organiser</div>
                <div>admin@seatline.dev — Admin</div>
              </div>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}