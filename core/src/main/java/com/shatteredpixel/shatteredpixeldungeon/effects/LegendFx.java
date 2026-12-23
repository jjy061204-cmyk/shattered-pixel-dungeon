/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 5성 전설 8명의 전용 공격 이펙트 (effects/legend/*.png, tools/art-src/summoner/legend_fx.py)
 *  시트: 128x128 14장 x 4줄 — 0 휘두르기1 · 1 휘두르기2(지팡이·활은 쏘는 순간) · 2 명중 · 3 네 번째 공격 마무리
 *  평타에는 쓰지 않고(SkillFx.basic), 배운 기술이 터질 때 그 기술에 어울리는 줄만 씀 — skill(). 5성 도트와 같은 굵기(0.5배)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

public class LegendFx extends Image {

	private static final String[] NAME = { "astrea", "lunaris", "elysia", "garon", "silphina", "barkan", "kael", "freya" };
	private static final int ASTREA = 0, LUNARIS = 1, ELYSIA = 2, GARON = 3, SILPHINA = 4, BARKAN = 5, KAEL = 6, FREYA = 7;

	private static final int SWING = 0, CAST = 1, IMPACT = 2, FINISH = 3;
	private static final int SIZE = 128, FRAMES = 14;
	private static final float SCALE = 0.5f;
	private static final float[] TIME = { 0.028f, 0.030f, 0.032f, 0.052f };

	//5성이 아니면 -1
	public static int index( SummonSignature s ){
		if (s == null) return -1;
		int i = s.ordinal() - SummonSignature.ASTREA.ordinal();
		return i >= 0 && i < NAME.length ? i : -1;
	}

	//지팡이·활: 붙으면 휘두르기 하나, 멀리선 1번 줄이 쏘는 순간
	private static boolean caster( int i ){
		return i == LUNARIS || i == ELYSIA || i == SILPHINA || i == FREYA;
	}

	private static float snap( float scale ){
		float z = Camera.main == null ? 1f : Camera.main.zoom;
		return Math.max( 1, Math.round( scale * z ) ) / z;
	}

	private final int row;
	private final float dur;
	private float delay, time = 0;

	private LegendFx( int legend, int row, float cx, float cy, float scale, float delay ){
		super( "effects/legend/" + NAME[legend] + ".png" );
		this.row = row;
		//근접형의 1번 줄은 두 번째 휘두르기
		this.dur = row > CAST ? TIME[row] : caster( legend ) ? TIME[row] : TIME[SWING];
		this.delay = delay;
		frame( 0, row * SIZE, SIZE, SIZE );
		origin.set( SIZE / 2f );
		this.scale.set( snap( SCALE * scale ) );
		x = cx - SIZE / 2f;
		y = cy - SIZE / 2f;
		visible = delay <= 0;
	}

	//오른쪽을 보고 그린 그림을 (dx, dy) 쪽으로 돌림. 왼쪽은 뒤집어서 위아래가 바뀌지 않게
	private void face( float dx, float dy ){
		if (dx < 0){
			flipHorizontal = true;
			angle = (float) Math.toDegrees( Math.atan2( -dy, -dx ) );
		} else {
			angle = (float) Math.toDegrees( Math.atan2( dy, dx ) );
		}
		frame( 0, row * SIZE, SIZE, SIZE );
	}

	@Override
	public void update(){
		super.update();
		if (delay > 0){
			delay -= Game.elapsed;
			if (delay > 0) return;
			visible = true;
		}
		time += Game.elapsed;
		int f = (int) (time / dur);
		if (f >= FRAMES) killAndErase();
		else frame( f * SIZE, row * SIZE, SIZE, SIZE );
	}

	private static boolean seen( int cell ){
		return Dungeon.level != null && cell >= 0 && cell < Dungeon.level.length() && Dungeon.level.heroFOV != null && Dungeon.level.heroFOV[cell];
	}

	private static PointF center( int cell ){
		return new PointF( (cell % Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE, (cell / Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE );
	}

	private static PointF dir( int from, int to ){
		PointF a = center( from ), b = center( to );
		float dx = b.x - a.x, dy = b.y - a.y, l = Math.max( 0.01f, (float) Math.sqrt( dx * dx + dy * dy ) );
		return new PointF( dx / l, dy / l );
	}

	//무기를 휘두르는 순간. second: 두 번째 휘두르기 모양
	public static void swing( int i, int from, int to, boolean second, float delay ){
		if (from == to || !(seen( from ) || seen( to ))) return;
		PointF c = center( from ), d = dir( from, to );
		LegendFx fx = new LegendFx( i, second && !caster( i ) ? 1 : 0, c.x + d.x * 16, c.y + d.y * 16 - 3, 1f, delay );
		fx.face( d.x, d.y );
		GameScene.effect( fx );
	}

	//쏘는 순간: 마법진은 바로 세운 채 겨눈 쪽 앞에, 활의 바람 고리는 화살 방향으로 돌려서
	private static void cast( int i, int from, int to ){
		if (!caster( i ) || from == to || !seen( from )) return;
		PointF c = center( from ), d = dir( from, to );
		LegendFx fx;
		if (i == SILPHINA){
			fx = new LegendFx( i, CAST, c.x, c.y - 3, 1f, 0 );
			fx.face( d.x, d.y );
		} else {
			fx = new LegendFx( i, CAST, c.x + d.x * 9 - 8, c.y + d.y * 9, 1f, 0 );
		}
		GameScene.effect( fx );
	}

	//맞은 순간
	public static void impact( int i, int from, int cell, float scale, float delay ){
		if (!seen( cell )) return;
		PointF c = center( cell );
		LegendFx fx = new LegendFx( i, IMPACT, c.x, c.y - 3, scale, delay );
		if (from != cell){
			PointF d = dir( from, cell );
			//화살은 날아온 쪽으로, 나머지는 좌우만
			if (i == SILPHINA) fx.face( d.x, d.y );
			else fx.face( d.x < 0 ? -1 : 1, 0 );
		}
		GameScene.effect( fx );
	}

	//배운 기술이 터질 때. 어울리는 그림이 없으면 false (기술별 공용 그림 SkillFx를 씀)
	public static boolean skill( int i, TamerPartner.Tpl t, int self, int foe ){
		int hero = Dungeon.hero.pos;
		switch (i){
			case ASTREA:
				switch (t){
					case DOUBLE:  swing( i, self, foe, false, 0 ); swing( i, self, foe, true, 0.16f ); return true;   //섬광 이연격
					case CLEAVE:  swing( i, self, foe, false, 0 ); return true;                                       //천 개의 전장
					case COUNTER: swing( i, self, foe, true, 0 ); return true;                                        //흘려 베기
					case EXECUTE: finish( i, self, foe ); return true;                                                //일섬
					default: return false;
				}
			case LUNARIS:
				switch (t){
					case PULSE_DAMAGE: finish( i, self, self ); return true;         //작은 유성
					case DOUBLE:       swing( i, self, foe, false, 0 ); return true; //쌍둥이 별
					case ON_HIT:       impact( i, self, foe, 0.8f, 0 ); return true;   //별자리 저주
					default: return false;
				}
			case ELYSIA:
				switch (t){
					case SHIELD_TAMER: finish( i, self, hero ); return true;         //성역
					case PULSE_DEBUFF: impact( i, self, self, 1.3f, 0 ); return true;//성광
					case BONUS_VS:     impact( i, self, foe, 1f, 0 ); return true;   //심판
					default: return false;
				}
			case GARON:
				switch (t){
					case CLEAVE:     swing( i, self, foe, false, 0 ); return true;   //대검 휩쓸기
					case LOW_HP_DMG: swing( i, self, foe, true, 0 ); return true;    //흉터의 기억
					case ON_HIT:     impact( i, self, foe, 0.8f, 0 ); return true;     //갑주 깨기
					case BONUS_VS:   finish( i, self, foe ); return true;            //용사냥꾼의 눈
					default: return false;
				}
			case SILPHINA:
				switch (t){
					case BARRAGE: finish( i, self, foe ); return true;               //폭풍 연사
					case ON_HIT:  impact( i, self, foe, 0.8f, 0 ); return true;        //꿰뚫어 박기
					default: return false;
				}
			case BARKAN:
				switch (t){
					case TAUNT:        finish( i, self, self ); return true;         //철벽
					case SHIELD_TAMER: impact( i, self, hero, 1f, 0 ); return true;  //주군 수호
					case KNOCK:        swing( i, self, foe, false, 0 ); return true; //방패 밀치기
					default: return false;
				}
			case KAEL:
				switch (t){
					case DOUBLE: swing( i, self, foe, false, 0 ); return true;       //쌍단검
					case ON_HIT: impact( i, self, foe, 0.8f, 0 ); return true;         //핏줄 긋기
					case AMBUSH: finish( i, self, foe ); return true;                //그림자 습격
					default: return false;
				}
			case FREYA:
				switch (t){
					case PULSE_DAMAGE: finish( i, self, self ); return true;         //눈보라
					case BONUS_VS:     swing( i, self, foe, false, 0 ); return true; //얼어붙은 적
					case ON_HIT:       impact( i, self, foe, 0.8f, 0 ); return true;   //얼음 화살
					default: return false;
				}
			default:
				return false;
		}
	}

	//가장 큰 한 방
	public static void finish( int i, int from, int cell ){
		if (!seen( cell )) return;
		PointF c = center( cell );
		LegendFx fx = new LegendFx( i, FINISH, c.x, c.y - 4, 1f, 0 );
		//내려찍는 가론만 때린 쪽에 맞춰 뒤집음
		if (i == GARON && cell % Dungeon.level.width() < from % Dungeon.level.width()) fx.face( -1, 0 );
		GameScene.effect( fx );
		switch (i){
			case GARON:
				PixelScene.shake( 1.2f, 0.25f );
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f, 0.8f );
				break;
			case BARKAN:
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.7f, 1.1f );
				break;
			case FREYA:
				Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.7f, 1.1f );
				break;
			case ASTREA: case KAEL:
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, i == KAEL ? 1.3f : 1.1f );
				break;
			default:
				Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 0.7f, i == LUNARIS ? 1.2f : 1f );
				break;
		}
	}

	//투사체: 쏘는 순간 이펙트와 함께 날아가고, 닿으면 callback
	public static void bolt( int i, int fromCell, CharSprite from, int cell, Callback callback ){
		if (from == null || from.parent == null){
			if (callback != null) callback.call();
			return;
		}
		cast( i, fromCell, cell );
		Char c = Actor.findChar( cell );
		PointF b = c != null && c.sprite != null ? c.sprite.destinationCenter() : DungeonTilemap.raisedTileCenterToWorld( cell );
		from.parent.add( new Bolt( i, from.center(), b, callback ) );
	}

	private static class Bolt extends Image {

		private static final int W = 64, H = 32, HEAD = 46;
		private final int row;
		private final PointF a, b;
		private final float len, speed;
		private float time = 0;
		private Callback callback;

		private Bolt( int i, PointF a, PointF b, Callback callback ){
			super( "effects/legend/bolt.png" );
			row = i;
			this.a = a;
			this.b = b;
			this.callback = callback;
			len = Math.max( 1f, PointF.distance( a, b ) );
			speed = i == SILPHINA ? 380f : i == KAEL ? 300f : 230f;
			origin.set( HEAD, H / 2f );
			scale.set( snap( SCALE ) );
			angle = (float) Math.toDegrees( Math.atan2( b.y - a.y, b.x - a.x ) );
			//왼쪽으로 날 때 십자·방패가 거꾸로 서지 않게
			flipVertical = b.x < a.x;
			set( 0 );
			place( 0 );
		}

		private void set( int f ){
			frame( f * W, row * H, W, H );
		}

		private void place( float t ){
			x = a.x + (b.x - a.x) * t - origin.x;
			y = a.y + (b.y - a.y) * t - origin.y;
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			set( (int) (time / 0.045f) % 6 );
			float t = time * speed / len;
			if (t < 1f){
				place( t );
				return;
			}
			killAndErase();
			Callback c = callback;
			callback = null;
			if (c != null) c.call();
		}
	}
}
