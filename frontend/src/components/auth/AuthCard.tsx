import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Brain, Sparkles, Mail, Lock, User as UserIcon, ArrowRight, Loader2, AlertCircle } from 'lucide-react';
import { AuthInput } from './AuthInput';
import { useAuth } from '../../context/AuthContext';

interface AuthCardProps {
  onSuccess?: () => void;
}

export const AuthCard: React.FC<AuthCardProps> = ({ onSuccess }) => {
  const [isLoginTab, setIsLoginTab] = useState<boolean>(true);
  const [email, setEmail] = useState<string>('');
  const [password, setPassword] = useState<string>('');
  const [fullName, setFullName] = useState<string>('');
  const [rememberMe, setRememberMe] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  const { login, register } = useAuth();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      if (isLoginTab) {
        await login(email, password);
      } else {
        if (!fullName.trim()) {
          setError('Please enter your full name');
          setIsSubmitting(false);
          return;
        }
        await register(email, password, fullName);
      }
      onSuccess?.();
    } catch (err: any) {
      const msg =
        err.response?.data?.detail || err.message || 'Authentication failed. Please verify your credentials.';
      setError(msg);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 16, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.35, ease: [0.16, 1, 0.3, 1] }}
      className="w-full max-w-[460px] rounded-[28px] glass-card-luxury p-7 sm:p-8 relative z-20 shadow-2xl border border-white/10 my-auto backdrop-blur-[20px]"
    >
      {/* TOP HEADER SECTION */}
      <div className="flex flex-col items-center text-center mb-6">
        {/* Compact 64x64px Gradient Logo Badge */}
        <motion.div
          whileHover={{ scale: 1.04 }}
          whileTap={{ scale: 0.96 }}
          className="w-16 h-16 rounded-[20px] bg-gradient-to-br from-[#8B5CF6] via-[#A855F7] to-[#C084FC] p-[1px] shadow-xl shadow-[#8B5CF6]/25 mb-4 relative group cursor-pointer"
        >
          <div className="w-full h-full rounded-[19px] bg-[#050816]/90 backdrop-blur-md flex items-center justify-center relative overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-tr from-[#8B5CF6]/30 via-transparent to-[#C084FC]/20 opacity-80 group-hover:opacity-100 transition-opacity duration-300" />
            <Brain className="w-8 h-8 text-[#C084FC] relative z-10 group-hover:scale-105 transition-transform duration-300" />
            <Sparkles className="w-3.5 h-3.5 text-purple-200 absolute top-2 right-2 z-10 animate-pulse" />
          </div>
        </motion.div>

        {/* Title & Subtitle */}
        <h1 className="text-2xl sm:text-[30px] font-extrabold text-white font-heading tracking-tight leading-tight">
          {isLoginTab ? 'Welcome Back' : 'Create Account'}
        </h1>
        <p className="text-slate-400 text-xs sm:text-sm mt-1 font-normal">
          {isLoginTab
            ? 'Sign in to access AI Research Copilot'
            : 'Get started with AI Research Copilot today'}
        </p>
      </div>

      {/* Error Alert Container */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, height: 0, marginBottom: 0 }}
            animate={{ opacity: 1, height: 'auto', marginBottom: 16 }}
            exit={{ opacity: 0, height: 0, marginBottom: 0 }}
            className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/25 flex items-start space-x-2.5 text-rose-300 text-xs overflow-hidden"
          >
            <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
            <span className="flex-1 font-medium">{error}</span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* AUTHENTICATION FORM */}
      <form onSubmit={handleSubmit} className="space-y-4">
        {!isLoginTab && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
          >
            <AuthInput
              id="fullName"
              name="fullName"
              type="text"
              label="Full Name"
              placeholder="Dr. Alexander Vance"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              icon={UserIcon}
              autoComplete="name"
            />
          </motion.div>
        )}

        <AuthInput
          id="email"
          name="email"
          type="email"
          label="Email Address"
          placeholder="researcher@company.com"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          icon={Mail}
          autoComplete="email"
        />

        <AuthInput
          id="password"
          name="password"
          type="password"
          label="Password"
          placeholder="••••••••••••"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          icon={Lock}
          autoComplete={isLoginTab ? 'current-password' : 'new-password'}
        />

        {/* Remember me & Forgot password row */}
        {isLoginTab && (
          <div className="flex items-center justify-between text-xs pt-0.5">
            <label className="flex items-center space-x-2 cursor-pointer text-slate-400 hover:text-slate-200 transition-colors">
              <input
                type="checkbox"
                checked={rememberMe}
                onChange={(e) => setRememberMe(e.target.checked)}
                className="w-3.5 h-3.5 rounded bg-[#0B1020] border-white/10 text-[#8B5CF6] focus:ring-[#8B5CF6]/30 cursor-pointer"
              />
              <span className="text-[11px] sm:text-xs">Remember me</span>
            </label>
            <a
              href="#forgot-password"
              onClick={(e) => e.preventDefault()}
              className="text-[11px] sm:text-xs font-medium text-[#C084FC] hover:text-white transition-colors duration-200 hover:underline"
            >
              Forgot password?
            </a>
          </div>
        )}

        {/* PRIMARY SIGN IN BUTTON (Height 56px, Border Radius 16px) */}
        <motion.button
          type="submit"
          disabled={isSubmitting}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="w-full h-[56px] rounded-[16px] text-sm font-bold text-white bg-gradient-to-r from-[#8B5CF6] via-[#A855F7] to-[#D946EF] flex items-center justify-center space-x-2 mt-5 cursor-pointer disabled:opacity-60 disabled:cursor-not-allowed shadow-lg shadow-purple-600/25 hover:shadow-purple-600/40 transition-all duration-200"
        >
          {isSubmitting ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin text-white" />
              <span>Authenticating...</span>
            </>
          ) : (
            <>
              <span>{isLoginTab ? 'Sign In' : 'Create Account'}</span>
              <ArrowRight className="w-4 h-4" />
            </>
          )}
        </motion.button>
      </form>

      {/* FOOTER SWITCHER */}
      <div className="mt-6 text-center text-xs text-slate-400 pt-3.5 border-t border-white/5">
        {isLoginTab ? (
          <span>
            Don't have an account?{' '}
            <button
              type="button"
              onClick={() => {
                setIsLoginTab(false);
                setError(null);
              }}
              className="font-semibold text-[#C084FC] hover:text-white transition-colors duration-200 underline ml-1 cursor-pointer"
            >
              Create Account
            </button>
          </span>
        ) : (
          <span>
            Already have an account?{' '}
            <button
              type="button"
              onClick={() => {
                setIsLoginTab(true);
                setError(null);
              }}
              className="font-semibold text-[#C084FC] hover:text-white transition-colors duration-200 underline ml-1 cursor-pointer"
            >
              Sign In
            </button>
          </span>
        )}
      </div>
    </motion.div>
  );
};
