/*
 * Mirror Pixel Dungeon — 예지의 부적 '한 수 앞' 그림: 적이 내디딜 칸에 선 푸른 잔상과, 다음 공격의 결과를 알리는 작은 표식.
 * 영웅이 움직이기 시작하면 스스로 사라짐. 무엇을 보여 줄지는 actors/mobs/Foretold
 */
package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Foretold;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.MovieClip;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

import java.util.ArrayList;

public class ForesightFX {

	//보여 줄 때마다 하나씩 오름. 옛 번호를 지닌 그림은 스스로 사라짐
	private static volatile int current = 0;

	public static void show( final ArrayList<Foretold> omens ){
		final int turn = ++current;
		if (omens.isEmpty()) return;
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call(){
				if (turn != current || !waiting() || !(ShatteredPixelDungeon.scene() instanceof GameScene)) return;
				for (Foretold o : omens){
					CharSprite look = o.mob.sprite;
					if (look == null || look.parent == null || !o.mob.isAlive()) continue;
					if (o.cell != -1) GameScene.groundEffect( new Shade( look, o.mob.pos, o.cell, turn ) );
					if (o.blow != Foretold.NONE) GameScene.effect( new Mark( look, o.blow == Foretold.HIT, turn ) );
				}
			}
		} );
	}

	private static boolean waiting(){
		return Dungeon.hero != null && Dungeon.hero.ready && Dungeon.hero.isAlive();
	}

	//나타나고 사라지는 정도 (0~1). 사라졌으면 -1
	private static float fade( float now, int turn ){
		if (turn == current && waiting()) return Math.min( 1f, now + Game.elapsed / 0.15f );
		now -= Game.elapsed / 0.1f;
		return now <= 0 ? -1 : now;
	}

	//한 턴 뒤의 모습
	private static class Shade extends MovieClip {

		private final int turn;
		private float shown = 0, time = 0;

		Shade( CharSprite look, int from, int cell, int turn ){
			super();
			int w = Dungeon.level.width();
			flipHorizontal = cell % w == from % w ? look.flipHorizontal : cell % w < from % w;
			copy( look );
			scale = new PointF( look.scale.x, look.scale.y );
			play( look.rest() );
			paused = true;
			resetColor();
			hardlight( 0.45f, 0.8f, 1.5f );
			point( look.worldToCamera( cell ) );
			alpha( 0 );
			this.turn = turn;
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			shown = fade( shown, turn );
			if (shown < 0) killAndErase();
			else alpha( shown * (0.5f + 0.1f * (float) Math.sin( time * 4f )) );
		}
	}

	//적의 왼쪽 어깨 위: 붉은 칼 = 맞음, 푸른 바람 = 빗나감
	private static class Mark extends Image {

		private final CharSprite look;
		private final int turn;
		private float shown = 0;

		Mark( CharSprite look, boolean hit, int turn ){
			super( Assets.Interfaces.FORESIGHT );
			frame( hit ? 0 : 9, 0, 9, 9 );
			this.look = look;
			this.turn = turn;
			alpha( 0 );
			follow();
		}

		private void follow(){
			x = PixelScene.align( look.bodyLeft() - 6 );
			y = PixelScene.align( look.bodyTop() - 6 );
		}

		@Override
		public void update(){
			super.update();
			shown = fade( shown, turn );
			if (shown < 0 || look.parent == null){
				killAndErase();
				return;
			}
			visible = look.visible;
			follow();
			alpha( shown );
		}
	}
}
