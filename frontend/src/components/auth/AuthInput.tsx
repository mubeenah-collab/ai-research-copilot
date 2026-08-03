import React, { useState } from 'react';
import type { LucideIcon } from 'lucide-react';
import { Eye, EyeOff, AlertTriangle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface AuthInputProps {
  id: string;
  name: string;
  type: string;
  label: string;
  placeholder: string;
  value: string;
  onChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
  icon: LucideIcon;
  required?: boolean;
  autoComplete?: string;
  error?: string;
}

export const AuthInput: React.FC<AuthInputProps> = ({
  id,
  name,
  type,
  label,
  placeholder,
  value,
  onChange,
  icon: Icon,
  required = true,
  autoComplete,
  error,
}) => {
  const [showPassword, setShowPassword] = useState<boolean>(false);
  const [isCapsLockOn, setIsCapsLockOn] = useState<boolean>(false);
  const isPasswordField = type === 'password';

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (isPasswordField) {
      setIsCapsLockOn(e.getModifierState('CapsLock'));
    }
  };

  const handleKeyUp = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (isPasswordField) {
      setIsCapsLockOn(e.getModifierState('CapsLock'));
    }
  };

  const inputType = isPasswordField ? (showPassword ? 'text' : 'password') : type;

  return (
    <div className="w-full space-y-1.5">
      <div className="flex items-center justify-between">
        <label htmlFor={id} className="block text-[11px] font-semibold text-slate-300 tracking-wider uppercase">
          {label}
        </label>

        {/* Caps Lock Alert Badge */}
        <AnimatePresence>
          {isPasswordField && isCapsLockOn && (
            <motion.div
              initial={{ opacity: 0, y: -4, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -4, scale: 0.95 }}
              className="flex items-center space-x-1 text-[10px] font-medium text-amber-400 bg-amber-500/10 border border-amber-500/20 px-2 py-0.5 rounded-full"
            >
              <AlertTriangle className="w-3 h-3 text-amber-400 shrink-0 animate-pulse" />
              <span>Caps Lock ON</span>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="relative group">
        {/* Left Input Icon (#94A3B8) */}
        <div className="absolute left-4 top-1/2 -translate-y-1/2 text-[#94A3B8] group-focus-within:text-[#A855F7] transition-colors duration-200 pointer-events-none z-10">
          <Icon className="w-5 h-5" />
        </div>

        {/* Text/Password Input Field: 56px height, 16px radius, 48px padding-left & right */}
        <input
          id={id}
          name={name}
          type={inputType}
          required={required}
          value={value}
          onChange={onChange}
          onKeyDown={handleKeyDown}
          onKeyUp={handleKeyUp}
          placeholder={placeholder}
          autoComplete={autoComplete}
          aria-invalid={!!error}
          aria-describedby={error ? `${id}-error` : undefined}
          className={`w-full h-[56px] glass-input pl-[48px] pr-[48px] rounded-[16px] text-sm font-medium text-white placeholder-[#6B7280] transition-all duration-200 border ${
            error
              ? 'border-rose-500/50 focus:border-rose-500 focus:ring-rose-500/20'
              : 'border-[rgba(139,92,246,0.15)] hover:border-[rgba(168,85,247,0.35)] focus:border-[#A855F7] focus:ring-4 focus:ring-[#A855F7]/15'
          }`}
        />

        {/* Right Toggle Password Button (#94A3B8) */}
        {isPasswordField && (
          <button
            type="button"
            onClick={() => setShowPassword(!showPassword)}
            tabIndex={0}
            aria-label={showPassword ? 'Hide password' : 'Show password'}
            className="absolute right-4 top-1/2 -translate-y-1/2 text-[#94A3B8] hover:text-white focus:text-[#A855F7] transition-colors duration-200 p-1 rounded-lg hover:bg-white/5 z-10"
          >
            {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
          </button>
        )}
      </div>

      {/* Field Error Message */}
      {error && (
        <p id={`${id}-error`} className="text-[11px] text-rose-400 mt-1 pl-0.5">
          {error}
        </p>
      )}
    </div>
  );
};
