/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 거대 슬라임 그림: 원작 슬라임 그림을 두 배 크기로 다시 찍은 것 (28x24)
 *
 * 한 칸(16)보다 넓어서 옆 칸 벽·문 그림에 가려 잘리던 문제가 있어,
 * 몸을 젤리처럼 늘이고 눌러 지금 칸의 생김새에 맞춤:
 *  - 양옆이 막힌 세로 복도·문간: 칸 폭에 맞게 홀쭉해지고, 위가 트였으면 그만큼 위로 솟음 (부피는 거의 그대로)
 *  - 위아래가 막힌 가로 복도: 납작하게 눌려 옆으로 퍼짐
 *  - 한쪽만 막힘: 막힌 쪽에서 밀려나 트인 쪽으로 쏠림
 *  - 옆 칸에 누가 서 있으면 그쪽만 살짝 눌림
 *  - 걸으면 나아가는 쪽으로 늘어나고, 한 칸 내려앉을 때마다 철퍽 퍼졌다가 출렁이며 돌아옴
 *  - 공격할 때 상대 쪽으로 쭉 뻗음, 가만히 있으면 숨 쉬듯 말랑거림
 * 모양은 스프링(덜 감쇠된 진동)으로 따라가서 늘 출렁이며 바뀜.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.PointF;

public class GiantSlimeSprite extends MobSprite {

	//그림 한 장 크기와 몸통(가만히 있을 때) 크기
	private static final float FW = 28, FH = 24;
	private static final float BW = 24, BH = 14;

	//한 칸 폭, 옆 칸으로 삐져나갈 수 있는 길이 (트임 / 누가 서 있음 / 막힘)
	private static final float CELL = 16;
	private static final float SIDE_FREE = 7f, SIDE_SOFT = 2f, SIDE_WALL = 0f;
	//위가 막혔을 때 몸통 높이 한계 (보통 몹이 윗칸에 걸치는 정도까지만)
	private static final float H_BLOCKED = 16f, H_FREE = 26f;

	//스프링
	private static final float K = 230f, DAMP = 8.5f;

	private float w = BW, h = BH, sh = 0;
	private float vw = 0, vh = 0, vs = 0;
	private float time = 0;
	private boolean wasMoving = false;
	private boolean active = false;

	public GiantSlimeSprite() {
		super();

		texture( "sprites/giant_slime.png" );

		TextureFilm frames = new TextureFilm( texture, 28, 24 );

		idle = new Animation( 3, true );
		idle.frames( frames, 0, 1, 1, 0 );

		run = new Animation( 8, true );
		run.frames( frames, 0, 2, 3, 3, 2, 0 );

		attack = new Animation( 12, false );
		attack.frames( frames, 2, 3, 4, 6, 5 );

		die = new Animation( 10, false );
		die.frames( frames, 0, 5, 6, 7 );

		play( idle );

		//발밑 가운데를 기준으로 늘이고 누름
		origin.set( FW / 2f, FH );
	}

	//크기가 바뀌어도 자리는 원래 그림 크기 기준 (발이 칸 바닥에 붙어 있게)
	@Override
	public PointF worldToCamera( int cell ) {
		final int csize = DungeonTilemap.SIZE;
		return new PointF(
				PixelScene.align( Camera.main, ((cell % Dungeon.level.width()) + 0.5f) * csize - width * 0.5f ),
				PixelScene.align( Camera.main, ((cell / Dungeon.level.width()) + 1.0f) * csize - height - csize * perspectiveRaise )
		);
	}

	@Override
	public void move( int from, int to ) {
		super.move( from, to );
		if (!active || Dungeon.level == null) return;
		int W = Dungeon.level.width();
		int dx = to % W - from % W, dy = to / W - from / W;
		//나아가는 쪽으로 쭉 늘어나며 출발
		if (dx != 0 && dy == 0){
			vw += 70f; vh -= 35f;
		} else if (dy != 0 && dx == 0){
			vh += 45f; vw -= 30f;
		} else {
			vw += 40f; vh += 25f;
		}
		vs += dx * 25f;
	}

	@Override
	public void attack( int cell ) {
		super.attack( cell );
		if (!active || ch == null || Dungeon.level == null) return;
		int W = Dungeon.level.width();
		int dx = cell % W - ch.pos % W, dy = cell / W - ch.pos / W;
		//상대 쪽으로 몸을 뻗음
		if (dy == 0){
			vw += 90f; vh -= 40f;
		} else {
			vh += 70f; vw -= 30f;
		}
		vs += Math.signum( dx ) * 45f;
	}

	@Override
	public void update() {
		super.update();

		active = ch != null && ch.sprite == this && Dungeon.level != null
				&& ch.pos >= 0 && ch.pos < Dungeon.level.length() && parent != null;
		if (!active){
			return;
		}

		float dt = Math.min( Game.elapsed, 0.05f );
		time += dt;

		//한 칸을 다 건너와 내려앉으면 철퍽 퍼짐
		if (wasMoving && !isMoving){
			vh -= 60f; vw += 70f;
		}
		wasMoving = isMoving;

		//── 지금 칸의 생김새로 목표 모양을 정함 ──
		Level lv = Dungeon.level;
		int W = lv.width();
		int pos = ch.pos;
		int x = pos % W;

		float L = side( x > 0 ? pos - 1 : -1 );
		float R = side( x < W - 1 ? pos + 1 : -1 );
		boolean upBlocked = blocked( pos - W ) || isDoor( pos );
		boolean downBlocked = blocked( pos + W );

		float maxW = CELL + L + R;
		float maxH = upBlocked ? H_BLOCKED : H_FREE;

		float tw = BW, th = BH;
		if (upBlocked && downBlocked){
			//가로 복도: 위아래에서 눌려 납작하게 옆으로 퍼짐
			th = BH * 0.82f;
			tw = BW * BH / th;
		}
		if (tw > maxW){
			//옆이 좁음: 홀쭉해지고 그만큼 키가 큼 (부피는 거의 그대로)
			float area = tw * th;
			tw = maxW;
			th = area / tw;
		}
		th = Math.min( th, maxH );

		//숨 쉬듯 말랑거림
		float breath = (float) Math.sin( time * 2.6f );
		th *= 1f + 0.035f * breath;
		tw *= 1f - 0.025f * breath;
		//한 칸을 건너는 동안은 쭉 늘어난 채로 미끄러짐
		if (isMoving){
			float wob = (float) Math.sin( time * 18f );
			tw *= 1f + 0.03f * wob;
			th *= 1f - 0.03f * wob;
		}

		//막힌 쪽에서 밀려나 트인 쪽으로 쏠림 (몸이 들어갈 자리 안에서만, 들어가면 가운데)
		float ts = fitShift( tw, L, R, 0 );

		//── 스프링으로 따라감 ──
		vw += (K * (tw - w) - DAMP * vw) * dt;
		vh += (K * (th - h) - DAMP * vh) * dt;
		vs += (K * (ts - sh) - DAMP * vs) * dt;
		w += vw * dt;
		h += vh * dt;
		sh += vs * dt;

		//출렁이더라도 벽 속으로 파고들지 않게
		w = Math.max( BW * 0.45f, Math.min( w, maxW + 1.5f ) );
		h = Math.max( BH * 0.5f, Math.min( h, maxH + 1.5f ) );
		sh = fitShift( w, L, R, sh );

		scale.set( w / BW, h / BH );
	}

	//폭 bw인 몸이 [-8-L, 8+R] 안에 들어가도록 want를 옮김
	private static float fitShift( float bw, float L, float R, float want ){
		float lo = -(CELL * 0.5f + L) + bw * 0.5f;
		float hi = (CELL * 0.5f + R) - bw * 0.5f;
		if (lo > hi) return (R - L) * 0.5f;
		return Math.max( lo, Math.min( hi, want ) );
	}

	//옆 칸으로 삐져나갈 수 있는 길이
	private float side( int c ){
		if (blocked( c )) return SIDE_WALL;
		Char other = Actor.findChar( c );
		if (other != null && other != ch && other.sprite != null && other.sprite.visible) return SIDE_SOFT;
		return SIDE_FREE;
	}

	private static boolean blocked( int c ){
		Level lv = Dungeon.level;
		if (c < 0 || c >= lv.length()) return true;
		return lv.solid[c] || isDoor( c );
	}

	private static boolean isDoor( int c ){
		Level lv = Dungeon.level;
		if (c < 0 || c >= lv.length()) return false;
		int t = lv.map[c];
		return t == Terrain.DOOR || t == Terrain.OPEN_DOOR || t == Terrain.LOCKED_DOOR
				|| t == Terrain.CRYSTAL_DOOR || t == Terrain.SECRET_DOOR;
	}

	//옆으로 쏠린 만큼 그림을 옮김 (자리 자체는 그대로라 이동·이펙트 위치는 영향 없음)
	@Override
	protected void updateMatrix() {
		if (!active || sh == 0){
			super.updateMatrix();
			return;
		}
		float ox = x;
		x += sh;
		super.updateMatrix();
		x = ox;
	}

	@Override
	public int blood() {
		return 0xFF88CC44;
	}
}
