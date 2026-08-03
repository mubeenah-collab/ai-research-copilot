import React from 'react';
import { AnimatedBackground } from './AnimatedBackground';
import { AuthCard } from './AuthCard';

interface LoginPageProps {
  onLoginSuccess?: () => void;
}

export const LoginPage: React.FC<LoginPageProps> = ({ onLoginSuccess }) => {
  return (
    <main className="min-h-screen w-full relative flex items-center justify-center bg-[#050816] p-4 sm:p-6 md:p-8 overflow-hidden selection:bg-[#8B5CF6]/30 selection:text-white">
      {/* Subtle Ambient Particle & Purple Glow Canvas */}
      <AnimatedBackground />

      {/* Single Centered Authentication Card */}
      <div className="w-full flex items-center justify-center relative z-10 my-auto">
        <AuthCard onSuccess={onLoginSuccess} />
      </div>
    </main>
  );
};
