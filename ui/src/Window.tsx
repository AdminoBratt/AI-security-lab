// A game-style window: drag it by its title bar, click to bring it forward, close with the button or Esc.
// It unfolds from its centre when opened and folds back into it when closed (Admino's pick, see hud.css).
import {useRef, type ReactNode} from 'react';
import {Heading} from '@astryxdesign/core/Heading';
import {Kbd} from '@astryxdesign/core/Kbd';
import {Button} from '@astryxdesign/core/Button';
import {Icon} from '@astryxdesign/core/Icon';

type Props = {
  title: string;
  hotkey: string;
  pos: {x: number; y: number};
  z: number;
  width: number;
  onMove: (p: {x: number; y: number}) => void;
  onFocus: () => void;
  onClose: () => void;
  folding: boolean; // closing: play the fold, then onFolded removes it
  onFolded: () => void;
  children: ReactNode;
};

export function Window({title, hotkey, pos, z, width, onMove, onFocus, onClose, folding, onFolded, children}: Props) {
  const grab = useRef<{dx: number; dy: number} | null>(null);
  return (
    <section
      className={folding ? 'panel folding' : 'panel'}
      role="dialog"
      aria-label={title}
      style={{left: pos.x, top: pos.y, zIndex: z, width}}
      onPointerDown={folding ? undefined : onFocus}
      onAnimationEnd={(e) => folding && e.target === e.currentTarget && onFolded()}
    >
      <div className="panel-glow" aria-hidden="true" />
      <header
        className="panel-bar"
        onPointerDown={(e) => {
          if ((e.target as HTMLElement).closest('button')) return;
          grab.current = {dx: e.clientX - pos.x, dy: e.clientY - pos.y};
          e.currentTarget.setPointerCapture(e.pointerId);
        }}
        onPointerMove={(e) => {
          if (!grab.current) return;
          // Keep the title bar on screen so a window can always be grabbed again.
          onMove({
            x: Math.min(Math.max(e.clientX - grab.current.dx, 60 - width), innerWidth - 60),
            y: Math.min(Math.max(e.clientY - grab.current.dy, 48), innerHeight - 40),
          });
        }}
        onPointerUp={() => (grab.current = null)}
      >
        <Heading level={2}>{title}</Heading>
        <Kbd keys={hotkey} />
        <Button label={`Close ${title}`} isIconOnly icon={<Icon icon="close" />} variant="ghost" size="sm" onClick={onClose} />
      </header>
      <div className="panel-body">{children}</div>
    </section>
  );
}
