import { onMount, onCleanup, createEffect } from 'solid-js';
import './DigitalTwin.css';

export default function DigitalTwin(props) {
  let canvasRef;
  let animationFrameId;

  // Simple 2D robot arm visualization
  const drawRobotArm = (ctx, joints) => {
    const width = ctx.canvas.width;
    const height = ctx.canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;

    // Clear canvas
    ctx.fillStyle = '#161616';
    ctx.fillRect(0, 0, width, height);

    // Draw grid
    ctx.strokeStyle = '#262626';
    ctx.lineWidth = 1;
    for (let i = 0; i < width; i += 40) {
      ctx.beginPath();
      ctx.moveTo(i, 0);
      ctx.lineTo(i, height);
      ctx.stroke();
    }
    for (let i = 0; i < height; i += 40) {
      ctx.beginPath();
      ctx.moveTo(0, i);
      ctx.lineTo(width, i);
      ctx.stroke();
    }

    // Robot arm parameters
    const baseRadius = 20;
    const link1Length = 80;
    const link2Length = 80;
    const link3Length = 60;
    const jointRadius = 8;

    // Joint angles (default to 0 if not provided)
    const j1 = joints[0] || 0; // Base rotation
    const j2 = joints[1] || 0; // Shoulder
    const j3 = joints[2] || 0; // Elbow
    const j4 = joints[3] || 0; // Wrist

    // Draw base
    ctx.fillStyle = '#0f62fe';
    ctx.beginPath();
    ctx.arc(centerX, centerY, baseRadius, 0, Math.PI * 2);
    ctx.fill();

    // Calculate link positions
    const link1EndX = centerX + link1Length * Math.cos(j2);
    const link1EndY = centerY - link1Length * Math.sin(j2);

    const link2EndX = link1EndX + link2Length * Math.cos(j2 + j3);
    const link2EndY = link1EndY - link2Length * Math.sin(j2 + j3);

    const link3EndX = link2EndX + link3Length * Math.cos(j2 + j3 + j4);
    const link3EndY = link2EndY - link3Length * Math.sin(j2 + j3 + j4);

    // Draw link 1
    ctx.strokeStyle = '#0f62fe';
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.lineTo(link1EndX, link1EndY);
    ctx.stroke();

    // Draw joint 1
    ctx.fillStyle = '#78a9ff';
    ctx.beginPath();
    ctx.arc(centerX, centerY, jointRadius, 0, Math.PI * 2);
    ctx.fill();

    // Draw link 2
    ctx.strokeStyle = '#42be65';
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(link1EndX, link1EndY);
    ctx.lineTo(link2EndX, link2EndY);
    ctx.stroke();

    // Draw joint 2
    ctx.fillStyle = '#6fdc8c';
    ctx.beginPath();
    ctx.arc(link1EndX, link1EndY, jointRadius, 0, Math.PI * 2);
    ctx.fill();

    // Draw link 3
    ctx.strokeStyle = '#ff7eb6';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(link2EndX, link2EndY);
    ctx.lineTo(link3EndX, link3EndY);
    ctx.stroke();

    // Draw joint 3
    ctx.fillStyle = '#ffafd2';
    ctx.beginPath();
    ctx.arc(link2EndX, link2EndY, jointRadius, 0, Math.PI * 2);
    ctx.fill();

    // Draw end effector
    ctx.fillStyle = '#ee5396';
    ctx.beginPath();
    ctx.arc(link3EndX, link3EndY, jointRadius + 2, 0, Math.PI * 2);
    ctx.fill();

    // Draw gripper (simplified)
    const gripperOpen = joints[5] || 0;
    const gripperSize = 15;
    const gripperGap = 5 + gripperOpen * 10;

    ctx.strokeStyle = '#fa4d56';
    ctx.lineWidth = 3;
    
    // Left gripper finger
    ctx.beginPath();
    ctx.moveTo(link3EndX - gripperGap, link3EndY);
    ctx.lineTo(link3EndX - gripperGap - gripperSize, link3EndY - gripperSize);
    ctx.stroke();

    // Right gripper finger
    ctx.beginPath();
    ctx.moveTo(link3EndX + gripperGap, link3EndY);
    ctx.lineTo(link3EndX + gripperGap + gripperSize, link3EndY - gripperSize);
    ctx.stroke();

    // Draw joint labels
    ctx.fillStyle = '#f4f4f4';
    ctx.font = '12px IBM Plex Mono';
    ctx.fillText(`J1: ${(j1 * 180 / Math.PI).toFixed(1)}°`, 10, 20);
    ctx.fillText(`J2: ${(j2 * 180 / Math.PI).toFixed(1)}°`, 10, 40);
    ctx.fillText(`J3: ${(j3 * 180 / Math.PI).toFixed(1)}°`, 10, 60);
    ctx.fillText(`J4: ${(j4 * 180 / Math.PI).toFixed(1)}°`, 10, 80);
  };

  const animate = () => {
    if (!canvasRef) return;
    
    const ctx = canvasRef.getContext('2d');
    const joints = props.armState?.joint_positions || [0, 0, 0, 0, 0, 0];
    
    drawRobotArm(ctx, joints);
    animationFrameId = requestAnimationFrame(animate);
  };

  onMount(() => {
    if (canvasRef) {
      const ctx = canvasRef.getContext('2d');
      canvasRef.width = canvasRef.offsetWidth;
      canvasRef.height = canvasRef.offsetHeight;
      animate();
    }
  });

  onCleanup(() => {
    if (animationFrameId) {
      cancelAnimationFrame(animationFrameId);
    }
  });

  // Re-render when armState changes
  createEffect(() => {
    if (props.armState && canvasRef) {
      const ctx = canvasRef.getContext('2d');
      const joints = props.armState.joint_positions || [0, 0, 0, 0, 0, 0];
      drawRobotArm(ctx, joints);
    }
  });

  return (
    <div class="digital-twin">
      <div class="digital-twin-header">
        <h3>Digital Twin - SO-ARM100</h3>
        <span class="urdf-path">SO101/so101_new_calib.urdf</span>
      </div>
      <canvas ref={canvasRef} class="robot-canvas"></canvas>
    </div>
  );
}
