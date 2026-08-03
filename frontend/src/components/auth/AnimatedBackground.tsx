import React, { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';

interface Particle {
  x: number;
  y: number;
  vx: number;
  vy: number;
  radius: number;
  alpha: number;
  pulseSpeed: number;
}

export const AnimatedBackground: React.FC = () => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    let animationFrameId: number;
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    let mouseX = width / 2;
    let mouseY = height / 2;
    let targetMouseX = mouseX;
    let targetMouseY = mouseY;

    const handleResize = () => {
      if (!canvas) return;
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    };

    const handleMouseMove = (e: MouseEvent) => {
      targetMouseX = e.clientX;
      targetMouseY = e.clientY;
    };

    window.addEventListener('resize', handleResize);
    window.addEventListener('mousemove', handleMouseMove);

    // Initialize 65 particle nodes for a sleek neural network field
    const particleCount = Math.min(Math.floor((width * height) / 18000), 75);
    const particles: Particle[] = [];

    for (let i = 0; i < particleCount; i++) {
      particles.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.4,
        vy: (Math.random() - 0.5) * 0.4,
        radius: Math.random() * 1.8 + 1,
        alpha: Math.random() * 0.5 + 0.25,
        pulseSpeed: Math.random() * 0.01 + 0.005,
      });
    }

    const draw = () => {
      // Smooth lerp mouse position
      mouseX += (targetMouseX - mouseX) * 0.05;
      mouseY += (targetMouseY - mouseY) * 0.05;

      ctx.clearRect(0, 0, width, height);

      // Deep dark futuristic background gradient (#030712 -> #050816 -> #0B1020)
      const bgGradient = ctx.createLinearGradient(0, 0, width, height);
      bgGradient.addColorStop(0, '#030712');
      bgGradient.addColorStop(0.5, '#050816');
      bgGradient.addColorStop(1, '#0b1020');
      ctx.fillStyle = bgGradient;
      ctx.fillRect(0, 0, width, height);

      // Render connected neural graph lines
      for (let i = 0; i < particles.length; i++) {
        const p1 = particles[i];

        // Particle position update with mouse influence parallax offset
        const parallaxX = (mouseX - width / 2) * 0.015 * (p1.radius / 2);
        const parallaxY = (mouseY - height / 2) * 0.015 * (p1.radius / 2);

        p1.x += p1.vx;
        p1.y += p1.vy;

        // Bounce at boundaries
        if (p1.x < 0 || p1.x > width) p1.vx *= -1;
        if (p1.y < 0 || p1.y > height) p1.vy *= -1;

        // Pulse alpha
        p1.alpha += p1.pulseSpeed;
        if (p1.alpha > 0.75 || p1.alpha < 0.2) {
          p1.pulseSpeed *= -1;
        }

        const renderX = p1.x + parallaxX;
        const renderY = p1.y + parallaxY;

        // Draw particle node
        ctx.beginPath();
        ctx.arc(renderX, renderY, p1.radius, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(192, 132, 252, ${p1.alpha})`;
        ctx.shadowBlur = 12;
        ctx.shadowColor = '#8b5cf6';
        ctx.fill();

        // Connect nearby nodes with subtle purple neural lines
        for (let j = i + 1; j < particles.length; j++) {
          const p2 = particles[j];
          const dx = p1.x - p2.x;
          const dy = p1.y - p2.y;
          const dist = Math.sqrt(dx * dx + dy * dy);

          if (dist < 130) {
            const lineAlpha = (1 - dist / 130) * 0.18;
            ctx.beginPath();
            ctx.moveTo(renderX, renderY);
            ctx.lineTo(p2.x + (mouseX - width / 2) * 0.015 * (p2.radius / 2), p2.y + (mouseY - height / 2) * 0.015 * (p2.radius / 2));
            ctx.strokeStyle = `rgba(168, 85, 247, ${lineAlpha})`;
            ctx.lineWidth = 0.8;
            ctx.shadowBlur = 0;
            ctx.stroke();
          }
        }
      }

      animationFrameId = requestAnimationFrame(draw);
    };

    draw();

    return () => {
      window.removeEventListener('resize', handleResize);
      window.removeEventListener('mousemove', handleMouseMove);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  return (
    <div className="fixed inset-0 pointer-events-none overflow-hidden z-0">
      {/* HTML5 Canvas Particle Neural Grid */}
      <canvas ref={canvasRef} className="absolute inset-0 block w-full h-full" />

      {/* Floating Purple Gradient Glow Orbs with Motion */}
      <motion.div
        animate={{
          scale: [1, 1.2, 1],
          opacity: [0.35, 0.55, 0.35],
          x: [0, 30, 0],
          y: [0, -40, 0],
        }}
        transition={{
          duration: 12,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
        className="absolute -top-32 -left-32 w-[550px] h-[550px] rounded-full bg-gradient-to-br from-[#8B5CF6]/30 via-[#A855F7]/20 to-transparent blur-[120px]"
      />

      <motion.div
        animate={{
          scale: [1.1, 0.9, 1.1],
          opacity: [0.3, 0.6, 0.3],
          x: [0, -35, 0],
          y: [0, 45, 0],
        }}
        transition={{
          duration: 15,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
        className="absolute -bottom-40 -right-32 w-[650px] h-[650px] rounded-full bg-gradient-to-tl from-[#C084FC]/25 via-[#8B5CF6]/20 to-transparent blur-[140px]"
      />

      <motion.div
        animate={{
          opacity: [0.15, 0.3, 0.15],
          scale: [0.95, 1.05, 0.95],
        }}
        transition={{
          duration: 9,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
        className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] rounded-full bg-radial from-[#8B5CF6]/15 via-purple-950/5 to-transparent blur-[160px]"
      />

      {/* Soft Vignette Overlay */}
      <div className="absolute inset-0 bg-radial from-transparent via-[#030712]/40 to-[#030712]/90" />
    </div>
  );
};
