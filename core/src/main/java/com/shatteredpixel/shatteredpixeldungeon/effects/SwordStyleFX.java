/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장의 검격 (12-26, 사용자 요청): 장착한 무기를 직접 휘두르고, 검술마다 휘두르는 방식이 다름
 *  북부 제식 — 내려베기·올려베기·찌르기 세 박자 / 남부 쾌검 — 한 번에 두세 획을 겹쳐 그음
 *  동방 발도 — 칼집에서 뽑는 순간 한 줄로 가르고 다시 꽂음 / 왕실 근위 — 높이 들었다가 무겁게 내려침
 *  서부 쌍검 — 두 손의 무기를 번갈아 긋고, 세 번째에는 양쪽에서 함께 교차
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight.AuraBlade;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle;
import com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome;
import com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AceOfSpades;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AkashicRecord;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ChainSickle;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ClawHammer;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Crossbow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Crowbar;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DuskHalberd;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Flail;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ForbiddenGrimoire;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Gauntlet;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Gloves;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Greataxe;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Greatshield;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.HandAxe;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.IronFan;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.LuckySeven;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PistonGauntlet;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Pyeongon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.RouletteShield;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.RoundShield;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Sai;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.StormAegis;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.TempestBow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.WarScythe;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Whip;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.WindFireWheels;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.gltextures.TextureCache;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class SwordStyleFX {

	// ── 휘둘러지는 무기: 때마다의 각도·자리·짙기를 이어 그림
	private static class Blade extends ItemSprite {
		//{ 시각, 각도, 앞으로 나간 거리, 짙기 (, 이때부터 휘두르는 쪽) }
		private final float[][] keys;
		private final float cx, cy, dirX, dirY, dir, lag, strength;
		private final int edge;
		private float lead;
		private float time = 0;

		Blade( Look look, PointF at, float dir, float lead, float[][] keys, float lag, float strength, int tint ){
			super( look.image, null );
			this.keys = keys;
			this.lag = lag;
			this.strength = strength;
			this.edge = look.edge;
			this.lead = lead;
			this.dir = dir;
			hold();
			double r = Math.toRadians( dir );
			dirX = (float) Math.cos( r );
			dirY = (float) Math.sin( r );
			cx = at.x;
			cy = at.y;
			scale.set( 1.15f );
			if (lag > 0) tint( (tint >> 16 & 0xFF) / 255f, (tint >> 8 & 0xFF) / 255f, (tint & 0xFF) / 255f, 0.6f );
			pose( 0 );
		}

		private Blade glow( float size ){
			scale.set( size );
			tint( rm + ra, gm + ga, bm + ba, 1f );
			return this;
		}

		//무기 그림은 손잡이가 왼쪽 아래, 끝이 오른쪽 위. 날이 휘두르는 쪽을 보도록, 반대로 휘두를 때는 그림을 뒤집어 쥠
		private void hold(){
			flipHorizontal = lead * edge < 0;
			updateFrame();
			updateVertices();
			origin.set( width * (flipHorizontal ? 0.84f : 0.16f), height * 0.84f );
		}

		private void pose( float t ){
			int i = 0;
			while (i < keys.length - 1 && keys[i + 1][0] <= t) i++;
			float[] a = keys[i], b = keys[Math.min( keys.length - 1, i + 1 )];
			for (int j = i; j >= 0; j--) if (keys[j].length > 4){
				if (keys[j][4] != lead){
					lead = keys[j][4];
					hold();
				}
				break;
			}
			float p = b[0] > a[0] ? Math.min( 1f, (t - a[0]) / (b[0] - a[0]) ) : 1f;
			float q = p * p * (3f - 2f * p);
			angle = dir + (flipHorizontal ? 135f : 45f) + a[1] + (b[1] - a[1]) * q;
			float f = a[2] + (b[2] - a[2]) * q;
			x = cx + dirX * f - origin.x;
			y = cy + dirY * f - origin.y;
			alpha( strength * (a[3] + (b[3] - a[3]) * p) );
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			float t = time - lag;
			if (t < 0) alpha( 0 );
			else if (t >= keys[keys.length - 1][0]) killAndErase();
			else pose( t );
		}
	}

	//그림이 많은 기술이 처음 나올 때 멈칫하지 않게 미리 읽음 (동방의 무심의 일격·무월참, 서부의 쌍룡 회천)
	public static void preload( final SwordStyle style ){
		if (style != SwordStyle.EAST && style != SwordStyle.TWIN && style != SwordStyle.HEAVY && style != SwordStyle.SAINT) return;
		Thread t = new Thread( "검격 그림 미리 읽기" ){
			@Override
			public void run(){
				try {
					for (FxSheet s : FxSheet.values())
						if (style == SwordStyle.SAINT ? s.file.contains( "/sword/x_" ) : style == SwordStyle.HEAVY ? s.file.contains( "/sword/h_" ) : style == SwordStyle.EAST ? s.file.contains( "/sword/e_" ) || s == FxSheet.U_MOON || s == FxSheet.U_NIGHT : s.file.contains( "/sword/t_" ) || s.file.contains( "/sword/w" )) TextureCache.preload( s.file );
				} catch (Throwable e){
					//미리 읽지 못하면 쓸 때 읽음
				}
			}
		};
		t.setDaemon( true );
		t.setPriority( Thread.MIN_PRIORITY );
		t.start();
	}

	//lead: 휘두르는 쪽 (1 시계 방향, -1 반대). 날이 언제나 이쪽을 봄
	static void blade( Look look, PointF at, float dir, float lead, int tint, float[]... keys ){
		if (look == null) return;
		//오러 블레이드: 날을 감싸는 오러 (한 치수 크고 빛깔에 물든 그림을 뒤에)
		if (AuraBlade.active( Dungeon.hero )){
			int c = AuraBlade.color( Dungeon.hero );
			GameScene.effect( new Blade( look, at, dir, lead, keys, 0.05f, 0.35f, c ).glow( 1.75f ) );
			GameScene.effect( new Blade( look, at, dir, lead, keys, 0.001f, 0.55f, c ).glow( 1.5f ) );
		}
		GameScene.effect( new Blade( look, at, dir, lead, keys, 0.036f, 0.22f, tint ) );
		GameScene.effect( new Blade( look, at, dir, lead, keys, 0.018f, 0.42f, tint ) );
		GameScene.effect( new Blade( look, at, dir, lead, keys, 0, 1f, tint ) );
	}

	//휘두르지 않고 쥐고만 있는 손
	private static void rest( Look look, PointF at, float dir, float lead, float turn, float seconds ){
		if (look != null) GameScene.effect( new Blade( look, at, dir, lead, new float[][]{ k( 0, turn, 0, 0.9f ), k( seconds * 0.7f, turn, 0, 0.9f ), k( seconds, turn, 0, 0 ) }, 0, 1f, 0 ) );
	}

	// ── 무기 그림과 날이 난 쪽 (1: 그림의 오른쪽 아래 — 환도·언월도처럼 휜 칼의 볼록한 쪽, -1: 왼쪽 위 — 외날 도끼·큰 낫처럼 날이 왼쪽으로 난 것)
	static class Look {
		final int image, edge;
		Look( int image, int edge ){ this.image = image; this.edge = edge; }
	}

	//휘두를 만한 모양의 무기만 (주먹·방패·쇠뇌·책 등은 칼바람만 그림)
	static Look look( KindOfWeapon w ){
		if (!(w instanceof MeleeWeapon)) return null;
		KindOfWeapon f = w instanceof EtherClay ? ((EtherClay) w).currentForm() : w;
		if (f == null || f instanceof Gloves || f instanceof Gauntlet || f instanceof PistonGauntlet || f instanceof Sai || f instanceof Whip || f instanceof Flail || f instanceof Crossbow
				|| f instanceof RoundShield || f instanceof Greatshield || f instanceof RouletteShield || f instanceof StormAegis || f instanceof WindFireWheels || f instanceof IronFan
				|| f instanceof TempestBow || f instanceof ForbiddenGrimoire || f instanceof AkashicRecord || f instanceof ArcaneTome) return null;
		boolean back = f instanceof Greataxe || f instanceof HandAxe || f instanceof DuskHalberd || f instanceof WarScythe || f instanceof AceOfSpades || f instanceof ChainSickle
				|| f instanceof ClawHammer || f instanceof Crowbar || f instanceof LuckySeven || f instanceof Pyeongon;
		return new Look( w.image(), back ? -1 : 1 );
	}

	static Look image( Hero hero ){ return look( hero.belongings.attackingWeapon() ); }

	private static boolean seen( CharSprite a, CharSprite b ){
		return a != null && b != null && a.parent != null && a.visible;
	}

	// ── 평타. step: 이어 때린 순서, power: 동방의 거합·남부의 연격, hit: 맞았는지(베인 자국)
	public static void attack( Hero hero, CharSprite foe, SwordStyle style, int step, int power, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		switch (style){
			case NORTH: north( hero, foe, step % 3, 1f, hit ); break;
			case SOUTH: south( hero, foe, step, power >= 3 ? 3 : 2, hit ); break;
			case EAST:  east( hero, foe, step, power >= 3 ? 1.2f : 1f, hit ); break;
			case ROYAL: royal( hero, foe, step, 1f, hit, step % 3 == 2 ); break;
			case HEAVY: heavy( hero, foe, step, 1f, hit ); break;
			default: break;
		}
	}

	static float side( float dir ){
		return Math.cos( Math.toRadians( dir ) ) >= -0.01 ? 1f : -1f;
	}

	// ── 북부 제식: 각 잡힌 세 박자
	public static void north( Hero hero, CharSprite foe, int step, float size, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step == 1 ? -1f : 1f);
		Look im = image( hero );
		if (step == 2){
			blade( im, a, dir, side( dir ), 0x9CC0E0, k( 0, 0, -7, 1 ), k( 0.10f, 0, 13 * size, 1 ), k( 0.17f, 0, 13 * size, 1 ), k( 0.28f, 0, 9, 0 ) );
			new SheetFX( FxSheet.N_THRUST ).at( a ).turn( dir ).delay( 0.035f ).show();
			if (hit) new SheetFX( FxSheet.N_CUT ).at( b ).turn( dir ).delay( 0.07f ).show();
			return;
		}
		blade( im, a, dir, s, 0x9CC0E0, k( 0, -105 * s, 0, 1 ), k( 0.10f, 35 * s, 0, 1 ), k( 0.16f, 35 * s, 0, 1 ), k( 0.28f, 38 * s, 0, 0 ) );
		new SheetFX( size > 1.2f ? FxSheet.N_ARCB : FxSheet.N_ARC ).at( a ).turn( dir, s < 0 ).show();
		if (hit) new SheetFX( FxSheet.N_CUT ).at( b ).turn( dir + 55 * s ).delay( 0.055f ).show();
	}

	public static void bash( Hero hero, CharSprite foe ){
		if (seen( hero.sprite, foe )) new SheetFX( FxSheet.N_BASH ).at( foe.center() ).turn( SheetFX.angle( hero.sprite.center(), foe.center() ) ).show();
	}

	// ── 남부 쾌검: 가는 획을 번개처럼 겹쳐 그음
	public static void south( Hero hero, CharSprite foe, int step, int cuts, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step % 2 == 0 ? 1f : -1f);
		if (cuts >= 3) blade( image( hero ), a, dir, s, 0xFFC060, k( 0, -75 * s, 0, 1, s ), k( 0.05f, 62 * s, 0, 1, -s ), k( 0.105f, -64 * s, 0, 1, s ), k( 0.13f, 0, -4, 1 ), k( 0.175f, 0, 12, 1 ), k( 0.29f, 0, 9, 0 ) );
		else blade( image( hero ), a, dir, s, 0xFFC060, k( 0, -75 * s, 0, 1, s ), k( 0.055f, 62 * s, 0, 1 ), k( 0.065f, 62 * s, 0, 1, -s ), k( 0.12f, -66 * s, 0, 1 ), k( 0.15f, -66 * s, 0, 1 ), k( 0.25f, -70 * s, 0, 0 ) );
		new SheetFX( FxSheet.S_ARC ).at( a ).turn( dir, s < 0 ).show();
		new SheetFX( FxSheet.S_ARC ).at( a ).turn( dir, s > 0 ).delay( 0.06f ).show();
		if (cuts >= 3) new SheetFX( FxSheet.S_THRUST ).at( a ).turn( dir ).delay( 0.12f ).show();
		if (!hit) return;
		new SheetFX( FxSheet.S_CUT ).at( b ).turn( dir + 48 * s ).delay( 0.03f ).show();
		new SheetFX( FxSheet.S_CUT ).at( b ).turn( dir - 52 * s ).delay( 0.09f ).show();
	}

	//한 획만: 삼연참·난무의 한 번
	public static void flick( Hero hero, CharSprite foe, int step, boolean wild ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = step % 2 == 0 ? 1f : -1f, tilt = wild ? Random.Float( -35, 35 ) : 0;
		blade( image( hero ), a, dir + tilt, s, 0xFFC060, k( 0, -80 * s, 0, 1 ), k( 0.06f, 66 * s, 0, 1 ), k( 0.08f, 66 * s, 0, 1 ), k( 0.17f, 72 * s, 0, 0 ) );
		new SheetFX( FxSheet.S_ARC ).at( a ).turn( dir + tilt, s < 0 ).show();
		new SheetFX( FxSheet.S_CUT ).at( b.x + Random.Float( -2, 2 ), b.y + Random.Float( -3, 3 ) ).turn( dir + tilt + 50 * s ).delay( 0.025f ).show();
	}

	//파고들며 찌르기: 질풍 보법
	public static void lunge( Hero hero, CharSprite foe ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b );
		blade( image( hero ), a, dir, side( dir ), 0xFFC060, k( 0, 0, -8, 1 ), k( 0.07f, 0, 14, 1 ), k( 0.13f, 0, 14, 1 ), k( 0.24f, 0, 10, 0 ) );
		new SheetFX( FxSheet.S_THRUST ).at( a ).turn( dir ).show();
		new SheetFX( FxSheet.S_CUT ).at( b ).turn( dir - 40 ).delay( 0.05f ).show();
		new SheetFX( FxSheet.S_CUT ).at( b ).turn( dir + 40 ).delay( 0.09f ).show();
	}

	// ── 동방 발도: 칼집에 넣은 채 → 뽑는 순간은 보이지 않고 한 줄만 → 베인 자리가 늦게 벌어짐 → 납도
	public static void east( Hero hero, CharSprite foe, int step, float size, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step % 2 == 0 ? 1f : -1f);
		draw( hero, a, dir, s );
		new SheetFX( size > 1.1f ? FxSheet.E_ARCB : FxSheet.E_ARC ).at( a ).turn( dir, s < 0 ).delay( 0.045f ).show();
		if (hit) new SheetFX( size > 1.1f ? FxSheet.E_LINE : FxSheet.E_LINES ).at( b ).turn( dir + 74 * s ).delay( 0.055f ).show();
	}

	private static final int MOON = 0xB49CF8;
	//칼을 다 꽂는 때 (뽑은 순간부터)
	private static final float SHEATHED = 0.31f;

	private static void draw( Hero hero, PointF a, float dir, float s ){ draw( hero, a, dir, s, 0 ); }

	//wait: 칼집에 넣은 채 기다리는 시간
	private static void draw( Hero hero, PointF a, float dir, float s, float wait ){
		float sheath = -158 * s;
		blade( image( hero ), a, dir, s, MOON, k( 0, sheath, -3, 1 ), k( wait + 0.045f, sheath, -4, 1 ), k( wait + 0.046f, 66 * s, 2, 0 ), k( wait + 0.075f, 70 * s, 2, 1 ), k( wait + 0.21f, 72 * s, 2, 1 ), k( wait + SHEATHED, sheath, -3, 1 ), k( wait + 0.35f, sheath, -5, 0 ) );
		PointF h = hilt( a, dir );
		new SheetFX( FxSheet.E_DRAW ).at( h ).delay( wait ).show();
		new SheetFX( FxSheet.E_DRAW ).at( h ).delay( wait + SHEATHED ).show();
	}

	private static PointF hilt( PointF a, float dir ){
		double r = Math.toRadians( dir + 180 );
		return new PointF( a.x + (float) Math.cos( r ) * 4, a.y + (float) Math.sin( r ) * 4 + 1 );
	}

	//칼을 다 꽂는 소리와 함께
	private static void click( PointF at, float when ){
		new SheetFX( FxSheet.E_DRAW ).at( at ).delay( when ).then( when, new Callback() {
			@Override
			public void call(){ Sample.INSTANCE.play( Assets.Sounds.CLICK, 0.7f, 0.75f ); }
		} ).show();
	}

	//일섬: 지나온 길에 남는 한 줄. 적마다의 자국은 칼을 꽂은 뒤에 벌어짐
	public static void dash( Hero hero, PointF from, PointF to ){
		float d = PointF.distance( from, to );
		if (d < 1f || hero.sprite == null || !hero.sprite.visible) return;
		float dir = SheetFX.angle( from, to );
		new SheetFX( FxSheet.E_LINE ).at( (from.x + to.x) / 2, (from.y + to.y) / 2 ).turn( dir ).show();
		draw( hero, to, dir, side( dir ) );
	}

	public static void opened( CharSprite foe, float turn, float delay ){
		if (foe != null && foe.parent != null) new SheetFX( FxSheet.E_LINES ).at( foe.center() ).turn( turn ).delay( delay ).show();
	}

	// ── 무심의 일격 (12-29): 고요한 파문 → 붓 한 획이 적을 두르는 먹빛 원 → 단 한 줄 → 칼을 다 꽂는 순간 원이 둘로 어긋나 흩어짐
	//원을 긋기 시작해서 휘두르는 동작에 들어가기까지
	public static final float STILL = 0.14f;
	private static SheetFX enso = null;

	public static void still( Hero hero, CharSprite foe ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ), sheath = -158 * s;
		new SheetFX( FxSheet.E_RIPPLE ).at( a.x, a.y + 6 ).lay();
		blade( image( hero ), a, dir, s, MOON, k( 0, sheath, -2, 0 ), k( 0.10f, sheath, -3, 1 ), k( 0.42f, sheath, -3, 1 ), k( 0.43f, sheath, -3, 0 ) );
		enso = new SheetFX( FxSheet.E_ENSO ).at( b ).flip( s < 0 ).hold( 0.5f );
		enso.show();
	}

	public static void voidCut( Hero hero, CharSprite foe ){
		PointF at = null;
		if (enso != null){
			if (enso.exists && enso.parent != null){
				at = new PointF( enso.x + enso.width / 2f, enso.y + enso.height / 2f );
				enso.killAndErase();
			}
			enso = null;
		}
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = at != null ? at : foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir );
		draw( hero, a, dir, s );
		click( hilt( a, dir ), SHEATHED );
		new SheetFX( FxSheet.E_MUSHIN ).at( b ).flip( s < 0 ).show();
	}

	// ── 왕실 근위: 검을 높이 들어 예를 갖춘 뒤 무겁게 내려침
	public static void royal( Hero hero, CharSprite foe, int step, float size, boolean hit, boolean crest ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step % 3 == 1 ? -1f : 1f);
		blade( image( hero ), a, dir, s, 0xFFD860, k( 0, -30 * s, 0, 1 ), k( 0.07f, -116 * s, -2, 1 ), k( 0.10f, -118 * s, -2, 1 ), k( 0.18f, 44 * s, 2, 1 ), k( 0.28f, 46 * s, 2, 1 ), k( 0.42f, 48 * s, 2, 0 ) );
		new SheetFX( size > 1.1f ? FxSheet.R_ARCB : FxSheet.R_ARC ).at( a ).turn( dir, s < 0 ).delay( 0.10f ).show();
		if (!hit) return;
		new SheetFX( FxSheet.R_CUT ).at( b ).turn( dir + 58 * s ).delay( 0.145f ).show();
		if (crest) new SheetFX( FxSheet.R_HIT ).at( b ).delay( 0.17f ).show();
	}

	// ── 서부 쌍검: hand 0 오른손을 위에서, 1 왼손을 아래에서, 2 양쪽에서 함께
	private static final int SEA = 0x7CE8DC;

	private static PointF hand( PointF at, float dir, float s, boolean left ){
		double r = Math.toRadians( dir + 90 );
		float d = (left ? 2.5f : -2.5f) * s;
		return new PointF( at.x + (float) Math.cos( r ) * d, at.y + (float) Math.sin( r ) * d );
	}

	public static void twin( Hero hero, CharSprite foe, int hand, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir );
		Look right = look( hero.belongings.weapon() ), left = look( hero.belongings.secondWep() );
		PointF ra = hand( a, dir, s, false ), la = hand( a, dir, s, true );
		boolean both = hand == 2;
		if (hand == 0) rest( left, la, dir, -s, 122 * s, 0.26f );
		if (hand == 1) rest( right, ra, dir, s, -122 * s, 0.26f );
		if (hand != 1){
			blade( right, ra, dir, s, SEA, k( 0, -112 * s, 0, 1 ), k( 0.09f, 36 * s, 1, 1 ), k( 0.16f, 40 * s, 1, 1 ), k( 0.28f, 42 * s, 1, 0 ) );
			new SheetFX( FxSheet.T_ARC ).at( a ).turn( dir, s < 0 ).show();
		}
		if (hand != 0){
			blade( left, la, dir, -s, SEA, k( 0, 112 * s, 0, 1 ), k( 0.09f, -36 * s, 1, 1 ), k( 0.16f, -40 * s, 1, 1 ), k( 0.28f, -42 * s, 1, 0 ) );
			new SheetFX( FxSheet.T_ARC ).at( a ).turn( dir, s > 0 ).show();
		}
		if (!hit) return;
		if (both) new SheetFX( FxSheet.T_CROSS ).at( b ).turn( dir ).delay( 0.05f ).show();
		else new SheetFX( FxSheet.T_CUT ).at( b ).turn( dir + (hand == 0 ? 52 : -52) * s ).delay( 0.05f ).show();
	}

	//가위 베기: 양쪽에서 맞물려 적 앞에서 만남
	public static void scissor( Hero hero, CharSprite foe ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir );
		blade( look( hero.belongings.weapon() ), hand( a, dir, s, false ), dir, s, SEA, k( 0, -104 * s, -3, 1 ), k( 0.05f, -110 * s, -3, 1 ), k( 0.13f, -4 * s, 7, 1 ), k( 0.21f, -2 * s, 7, 1 ), k( 0.32f, -2 * s, 5, 0 ) );
		blade( look( hero.belongings.secondWep() ), hand( a, dir, s, true ), dir, -s, SEA, k( 0, 104 * s, -3, 1 ), k( 0.05f, 110 * s, -3, 1 ), k( 0.13f, 4 * s, 7, 1 ), k( 0.21f, 2 * s, 7, 1 ), k( 0.32f, 2 * s, 5, 0 ) );
		new SheetFX( FxSheet.T_CROSS ).at( b ).turn( dir ).delay( 0.09f ).show();
		new SheetFX( FxSheet.T_CUT ).at( b ).turn( dir ).delay( 0.12f ).show();
	}

	//회오리 베기: 두 무기를 펼친 채 한 바퀴
	public static void whirl( Hero hero, Iterable<Char> foes ){
		if (hero.sprite == null || !hero.sprite.visible) return;
		PointF a = hero.sprite.center();
		blade( look( hero.belongings.weapon() ), a, -90, 1f, SEA, k( 0, 0, 0, 1 ), k( 0.30f, 400, 0, 1 ), k( 0.40f, 420, 0, 0 ) );
		blade( look( hero.belongings.secondWep() ), a, 90, 1f, SEA, k( 0, 0, 0, 1 ), k( 0.30f, 400, 0, 1 ), k( 0.40f, 420, 0, 0 ) );
		new SheetFX( FxSheet.T_SPIN ).at( a ).show();
		int n = 0;
		for (Char c : foes) if (c.sprite != null && c.sprite.visible) new SheetFX( FxSheet.T_CUT ).at( c.sprite.center() ).turn( SheetFX.angle( a, c.sprite.center() ) + 90 ).delay( 0.05f + 0.03f * (n++ % 6) ).show();
	}

	// ── 칼날 던지기: 빙글빙글 돌며 날아갔다가 손으로 돌아옴
	public interface Flight {
		void pass( int n, boolean back );   //n번째 적을 지나감
		void caught();                      //손으로 돌아옴
	}

	public static void hurl( Hero hero, boolean left, PointF to, java.util.ArrayList<PointF> foes, Flight then ){
		KindOfWeapon w = left ? hero.belongings.secondWep() : hero.belongings.weapon();
		GameScene.effect( new Hurled( w, hero.sprite.center(), to, foes, then ) );
	}

	private static class Hurled extends ItemSprite {
		private static final float SPEED = 260f;
		private final PointF from, to;
		private final java.util.ArrayList<PointF> foes;
		private final Flight then;
		private final float far, spin;
		private float gone = 0, puff = 0;
		private int next = 0;
		private boolean back = false;

		Hurled( KindOfWeapon w, PointF from, PointF to, java.util.ArrayList<PointF> foes, Flight then ){
			super( w == null ? com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet.WEAPON_HOLDER : w.image(), null );
			this.from = from;
			this.to = to;
			this.foes = foes;
			this.then = then;
			far = Math.max( 1f, PointF.distance( from, to ) );
			spin = to.x >= from.x ? 1080f : -1080f;
			Look k = look( w );
			flipHorizontal = k != null && spin * k.edge < 0;
			updateFrame();
			updateVertices();
			origin.set( width / 2f, height / 2f );
			scale.set( 1.1f );
			place();
		}

		private void place(){
			float p = gone / far;
			x = from.x + (to.x - from.x) * p - origin.x;
			y = from.y + (to.y - from.y) * p - origin.y;
		}

		@Override
		public void update(){
			super.update();
			angle += spin * Game.elapsed;
			gone += (back ? -SPEED : SPEED) * Game.elapsed;
			puff -= Game.elapsed;
			if (puff <= 0){
				puff = 0.045f;
				new SheetFX( FxSheet.T_WHEEL ).at( x + origin.x, y + origin.y ).show();
			}
			if (!back){
				while (next < foes.size() && gone >= Math.min( far, PointF.distance( from, foes.get( next ) ) ) - 1f) cut( next++, false );
				if (gone >= far){
					gone = far;
					back = true;
					next = foes.size() - 1;
				}
			} else {
				while (next >= 0 && gone <= PointF.distance( from, foes.get( next ) ) - 4f) cut( next--, true );
				if (gone <= 0){
					gone = 0;
					killAndErase();
					then.caught();
					return;
				}
			}
			place();
		}

		private void cut( int n, boolean back ){
			new SheetFX( FxSheet.T_CUT ).at( foes.get( n ) ).turn( SheetFX.angle( from, to ) + (back ? -48 : 48) ).show();
			then.pass( n, back );
		}
	}

	// ── 변경 중검: 어깨 뒤로 크게 젖혔다가 온몸의 무게를 실어 내려침 (12-29)
	private static final int CLOD = 0xD8A878;

	public static void heavy( Hero hero, CharSprite foe, int step, float size, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step % 2 == 0 ? 1f : -1f);
		blade( image( hero ), a, dir, s, CLOD, k( 0, -70 * s, -2, 1 ), k( 0.09f, -142 * s, -4, 1 ), k( 0.13f, -145 * s, -4, 1 ), k( 0.24f, 48 * s, 4, 1 ), k( 0.36f, 52 * s, 4, 1 ), k( 0.50f, 54 * s, 3, 0 ) );
		new SheetFX( size > 1.1f ? FxSheet.H_ARCB : FxSheet.H_ARC ).at( a ).turn( dir, s < 0 ).delay( 0.13f ).show();
		if (hit) new SheetFX( FxSheet.H_CUT ).at( b ).turn( dir + 62 * s ).delay( 0.20f ).show();
	}

	//지면 가르기: 적 너머로 땅이 갈라져 나감
	public static void rift( int from, java.util.List<Integer> run ){
		int last = from, n = 0;
		for (int c : run){
			PointF p = MageFX.floor( last ), q = MageFX.floor( c );
			new SheetFX( FxSheet.H_RIFT ).at( (p.x + q.x) / 2, (p.y + q.y) / 2 ).turn( SheetFX.angle( p, q ) ).delay( 0.04f * n++ ).show();
			last = c;
		}
	}

	//휘몰아치기: 크게 한 바퀴
	public static void sweep( Hero hero, Iterable<Char> foes ){
		if (hero.sprite == null || !hero.sprite.visible) return;
		PointF a = hero.sprite.center();
		blade( image( hero ), a, -90, 1f, CLOD, k( 0, -40, -2, 1 ), k( 0.08f, -60, -3, 1 ), k( 0.40f, 340, 4, 1 ), k( 0.52f, 352, 3, 0 ) );
		for (int i = 0; i < 3; i++) new SheetFX( FxSheet.H_ARCB ).at( a ).turn( -90 + 120 * i ).delay( 0.08f + 0.09f * i ).show();
		int n = 0;
		for (Char c : foes) if (c.sprite != null && c.sprite.visible) new SheetFX( FxSheet.H_CUT ).at( c.sprite.center() ).turn( SheetFX.angle( a, c.sprite.center() ) + 90 ).delay( 0.10f + 0.03f * (n++ % 6) ).show();
	}

	// ── 파성격 (12-29 밤, 사용자 요청: 더 디테일하게): 무기를 머리 위로 들어 올리는 동안 적의 자세가 벽돌 성벽으로 쌓이고, 내리찍는 순간 벽돌이 한 장씩 깨져 날아감.
	//이미 자세가 무너진 적(open)은 반쯤 무너진 성벽이고, 갈라진 땅에서 달아오른 빛이 새어 나옴
	public static final float HEAVE = 0.34f;    //들어 올리는 시간. 이어지는 휘두르는 동작(약 0.27초)이 끝나는 순간에 무기가 닿음
	private static SheetFX rampart = null;

	public static void heave( Hero hero, CharSprite foe, boolean open ){
		if (rampart != null) rampart.killAndErase();
		rampart = null;
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ), fall = HEAVE + 0.13f;
		new SheetFX( FxSheet.H_HEAVE ).at( a.x, a.y + 2 ).lay();
		rampart = new SheetFX( open ? FxSheet.H_RUIN : FxSheet.H_WALL ).at( gate( dir, b ) ).hold( 0.6f );
		rampart.show();
		blade( image( hero ), a, dir, s, CLOD, k( 0, -40 * s, -1, 1 ), k( 0.16f, -150 * s, -4, 1 ), k( 0.24f, -146 * s, -4, 1 ), k( 0.32f, -152 * s, -5, 1 ), k( 0.40f, -147 * s, -5, 1 ), k( fall, -156 * s, -5, 1 ),
				k( fall + 0.135f, 48 * s, 5, 1 ), k( fall + 0.36f, 50 * s, 5, 1 ), k( fall + 0.50f, 50 * s, 4, 0 ) );
		new SheetFX( FxSheet.H_SIEGE ).at( a ).turn( dir, s < 0 ).delay( fall - 0.02f ).show();
	}

	//적의 앞을 막아선 성벽의 밑변
	private static PointF gate( float dir, PointF foe ){
		double r = Math.toRadians( dir );
		return new PointF( foe.x - (float) Math.cos( r ) * 4, foe.y + 9 - (float) Math.sin( r ) * 2 );
	}

	//무기가 닿은 순간
	public static void breaker( Hero hero, CharSprite foe, boolean open ){
		PointF at = null;
		if (rampart != null){
			if (rampart.exists && rampart.parent != null) at = new PointF( rampart.x + rampart.sheet.ox, rampart.y + rampart.sheet.oy );
			rampart.killAndErase();
			rampart = null;
		}
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir );
		if (at == null) at = gate( dir, b );
		new SheetFX( open ? FxSheet.H_GROUND2 : FxSheet.H_GROUND ).at( b.x, b.y + 4 ).lay();
		new SheetFX( FxSheet.H_DUST ).at( b.x, b.y + 6 ).delay( 0.05f ).lay();
		new SheetFX( open ? FxSheet.H_RUINED : FxSheet.H_FALLEN ).at( at ).show();
		SheetFX cut = new SheetFX( FxSheet.H_CRUSH ).at( b ).turn( dir + 62 * s );
		if (open) cut.tone( 0xFFC088 );
		cut.show();
		PixelScene.shake( open ? 4 : 3, 0.35f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.9f, open ? 0.9f : 1.15f );
	}

	//곁의 적에게는 튄 벽돌이 날아가 박힘
	public static void debris( CharSprite from, CharSprite foe, int n ){
		if (from == null || foe == null || foe.parent == null || !foe.visible) return;
		new SheetFX( FxSheet.H_CHIP ).at( foe.center() ).turn( SheetFX.angle( from.center(), foe.center() ) ).delay( 0.07f + 0.03f * n ).show();
	}

	//산 무너뜨리기: 내려앉은 자리에서 땅이 부서짐
	public static void slam( Hero hero ){
		if (hero.sprite == null || !hero.sprite.visible) return;
		PointF a = hero.sprite.center();
		new SheetFX( FxSheet.H_SLAM ).at( a.x, a.y + 2 ).show();
		blade( image( hero ), new PointF( a.x + 5, a.y - 1 ), 90, 1f, CLOD, k( 0, -20, 0, 1 ), k( 0.06f, 0, 5, 1 ), k( 0.40f, 0, 5, 1 ), k( 0.55f, 0, 4, 0 ) );
	}

	// ── 오러 블레이드 (흰 그림을 검술 빛깔로 물들임)
	public static void aura( Hero hero, CharSprite foe, SwordStyle style, int step, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		int color = AuraBlade.color( hero );
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step % 2 == 1 ? -1f : 1f), late = style == SwordStyle.HEAVY ? 0.13f : style == SwordStyle.ROYAL ? 0.10f : style == SwordStyle.EAST ? 0.045f : 0f;
		new SheetFX( FxSheet.U_ARC ).at( a ).turn( dir, s < 0 ).delay( late ).tone( color ).show();
		if (style == SwordStyle.TWIN) new SheetFX( FxSheet.U_ARC ).at( a ).turn( dir, s > 0 ).delay( late + 0.03f ).tone( color ).show();
		if (PointF.distance( a, b ) > 26) fly( a, b, color, late );
		if (hit) new SheetFX( FxSheet.U_CUT ).at( b ).turn( dir + 56 * s ).delay( late + 0.05f ).tone( color ).show();
	}

	//검기가 날아감
	private static void fly( final PointF from, final PointF to, int color, float delay ){
		SheetFX w = new SheetFX( FxSheet.U_WAVE ){
			private float gone = 0;
			private final float far = Math.max( 1f, PointF.distance( from, to ) );
			@Override
			public void update(){
				super.update();
				if (!visible) return;
				gone += 420f * Game.elapsed;
				float p = gone / far;
				if (p >= 1f) killAndErase();
				else at( from.x + (to.x - from.x) * p, from.y + (to.y - from.y) * p );
			}
		};
		w.at( from ).turn( SheetFX.angle( from, to ) ).loop().delay( delay ).tone( color ).show();
	}

	public static void pierce( Hero hero, int cell, int color ){
		if (hero.sprite != null && hero.sprite.visible) fly( hero.sprite.center(), MageFX.middle( cell ), color, 0 );
	}

	public static void echo( Hero hero, CharSprite foe, int color ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b );
		new SheetFX( FxSheet.U_CUT ).at( b.x + Random.Float( -2, 2 ), b.y + Random.Float( -2, 2 ) ).turn( dir - 50 ).delay( 0.12f ).tone( color ).show();
	}

	public static void spark( CharSprite foe, int color ){
		if (foe != null && foe.parent != null) new SheetFX( FxSheet.U_CUT ).at( foe.center() ).turn( Random.Float( 360 ) ).delay( 0.06f ).tone( color ).show();
	}

	//적 둘레로 퍼지는 충격파
	public static void shock( CharSprite foe, int color ){
		if (foe != null && foe.parent != null) new SheetFX( FxSheet.U_SHOCK ).at( foe.center().x, foe.center().y + 4 ).tone( color ).show();
	}

	//오러를 두름
	public static void kindle( CharSprite s, int color ){
		if (s == null || s.parent == null) return;
		new SheetFX( FxSheet.U_SHOCK ).on( s, 0, 4 ).tone( color ).show();
		new Flare( 7, 26 ).color( color, true ).show( s, 0.9f );
	}

	//공방일체: 공격은 붉은, 방어는 푸른 문장
	public static void unity( CharSprite s, boolean guard ){
		if (s == null || s.parent == null) return;
		SheetFX f = new SheetFX( FxSheet.R_HIT ).on( s, 0, 0 );
		if (guard) f.hardlight( 0.55f, 0.85f, 1.6f );
		else f.hardlight( 1.2f, 0.5f, 0.5f );
		f.show();
	}

	// ── 오의
	//베인 자국 하나를 검술에 맞게
	public static void cut( CharSprite foe, SwordStyle style, PointF from ){
		if (foe == null || foe.parent == null) return;
		FxSheet c = style == SwordStyle.TWIN ? FxSheet.T_CUT : style == SwordStyle.SOUTH ? FxSheet.S_CUT : style == SwordStyle.ROYAL ? FxSheet.R_CUT : style == SwordStyle.HEAVY ? FxSheet.H_CUT : FxSheet.N_CUT;
		new SheetFX( c ).at( foe.center() ).turn( SheetFX.angle( from, foe.center() ) + (Random.Int( 2 ) == 0 ? 50 : -50) ).show();
	}

	//군기 돌격: 창처럼 내민 검이 길을 뚫음
	public static void march( final Hero hero, java.util.List<Integer> lane ){
		if (hero.sprite == null || !hero.sprite.visible) return;
		PointF a = hero.sprite.center(), b = MageFX.middle( lane.get( lane.size() - 1 ) );
		float dir = SheetFX.angle( a, b );
		new SheetFX( FxSheet.N_THRUST ).at( a ).turn( dir ).show();
		int n = 0;
		for (int c : lane){
			PointF p = MageFX.middle( c );
			boolean up = n % 2 == 0;
			new SheetFX( FxSheet.N_ARCB ).at( p ).turn( dir, up ).delay( 0.05f + 0.045f * n ).show();
			CellEmitter.bottom( c ).start( Speck.factory( Speck.DUST ), 0.05f, 2 );
			n++;
		}
		new SheetFX( FxSheet.N_THRUST ).at( b ).turn( dir ).delay( 0.06f + 0.04f * lane.size() ).show();
	}

	//천 자루의 바늘: 적의 곁에서 불쑥 나타나 한 번 그음
	public static void needle( Hero hero, CharSprite foe, int n ){
		if (foe == null || foe.parent == null) return;
		PointF b = foe.center();
		float dir = Random.Float( 360 ), s = n % 2 == 0 ? 1f : -1f;
		double r = Math.toRadians( dir );
		PointF p = new PointF( b.x - (float) Math.cos( r ) * 13, b.y - (float) Math.sin( r ) * 13 );
		blade( image( hero ), p, dir, s, 0xFFC060, k( 0, -80 * s, 0, 1 ), k( 0.06f, 66 * s, 0, 1 ), k( 0.08f, 66 * s, 0, 1 ), k( 0.15f, 72 * s, 0, 0 ) );
		new SheetFX( FxSheet.S_ARC ).at( p ).turn( dir, s < 0 ).show();
		new SheetFX( FxSheet.S_CUT ).at( b ).turn( dir + 50 * s ).delay( 0.025f ).show();
	}

	// ── 무월참 (12-29): 달이 이지러지는 동안 앞이 밤에 잠기고, 달이 사라진 순간 검은 그믐달이 통째로 가름. 베인 자리는 늦게 벌어짐
	public static final float MOONLESS = 0.40f, MOON_CUT = MOONLESS + 0.16f;

	public static void moonless( Hero hero, int cell, Iterable<Integer> cells, Iterable<Char> foes ){
		if (hero.sprite == null || !hero.sprite.visible) return;
		PointF a = hero.sprite.center();
		float dir = SheetFX.angle( a, MageFX.middle( cell ) ), s = side( dir );
		draw( hero, a, dir, s, MOONLESS - 0.04f );
		new SheetFX( FxSheet.U_MOON ).at( a.x, a.y - 30 ).show();
		for (int c : cells){
			if (c == hero.pos || Dungeon.level.solid[c] || !Dungeon.level.heroFOV[c]) continue;
			night( c, Dungeon.level.trueDistance( hero.pos, c ) );
		}
		new SheetFX( FxSheet.U_NIGHT ).at( a ).turn( dir ).delay( MOONLESS ).show();
		int n = 0;
		for (Char c : foes) if (c.sprite != null) opened( c.sprite, dir + 90 + (n % 2 == 0 ? 14 : -14), MOON_CUT - 0.03f + 0.03f * (n++ % 5) );
	}

	//밤에 잠긴 바닥 한 칸과 그 위의 별. 가까운 데부터 어두워지고, 갈린 뒤 가까운 데부터 걷힘
	private static void night( int cell, float far ){
		PointF p = MageFX.middle( cell );
		GameScene.floorEffect( new Night( 0xFF0E0820, p.x - 8, p.y - 8, 16, 0.62f, far ) );
		for (int i = Random.Int( 3 ); i > 0; i--)
			GameScene.floorEffect( new Night( i == 2 ? 0xFFE8DCFF : 0xFF9C7CF0, p.x - 8 + Random.Int( 1, 15 ), p.y - 8 + Random.Int( 1, 15 ), 1, 0.9f, far ) );
	}

	private static class Night extends Image {
		private final float deep, in, out;
		private float time = 0;

		Night( int color, float x, float y, float size, float deep, float far ){
			super( TextureCache.createSolid( color ) );
			this.deep = deep;
			in = 0.05f * far;
			out = MOONLESS + 0.10f + 0.05f * far;
			origin.set( 0, 0 );
			scale.set( size );
			this.x = x;
			this.y = y;
			alpha( 0 );
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			if (time > out + 0.24f) killAndErase();
			else alpha( deep * Math.max( 0, Math.min( 1f, (time - in) / 0.14f ) ) * (1f - Math.max( 0, time - out ) / 0.24f) );
		}
	}

	//왕의 심판: 가까운 셋에게는 검이 내리꽂히고, 나머지는 문장이 박힘
	public static void judge( java.util.List<CharSprite> foes ){
		int n = 0;
		for (CharSprite c : foes){
			if (c == null || c.parent == null) continue;
			PointF p = c.center();
			if (n++ < 3) new SheetFX( FxSheet.R_JUDGE ).at( p.x, p.y + 5 ).show();
			else new SheetFX( FxSheet.R_HIT ).at( p ).delay( 0.15f ).show();
		}
	}

	//쌍룡 회천: 용의 송곳니가 맞물림 (휘감아 도는 두 용은 TwinDragons)
	public static void fang( CharSprite foe ){
		if (foe != null && foe.parent != null) new SheetFX( FxSheet.W_FANG ).at( foe.center() ).show();
	}

	//튕겨 낸 뒤의 되받아치기
	public static void riposte( Hero hero, CharSprite foe, SwordStyle style ){
		if (!seen( hero.sprite, foe )) return;
		if (style != SwordStyle.ROYAL){
			flick( hero, foe, Random.Int( 2 ), false );
			return;
		}
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b );
		blade( image( hero ), a, dir, side( dir ), 0xFFD860, k( 0, 0, -6, 1 ), k( 0.08f, 0, 12, 1 ), k( 0.16f, 0, 12, 1 ), k( 0.27f, 0, 8, 0 ) );
		new SheetFX( FxSheet.R_HIT ).at( b ).delay( 0.05f ).show();
	}

	//몸을 감싸는 문장 (수호의 맹세·철벽)
	public static void oath( CharSprite s ){
		if (s != null && s.parent != null) new SheetFX( FxSheet.R_OATH ).on( s, 0, 0 ).show();
	}

	public static void wall( CharSprite s ){
		if (s != null && s.parent != null) new SheetFX( FxSheet.R_WALL ).on( s, 0, 0 ).show();
	}

	static float[] k( float time, float turn, float forward, float alpha ){ return new float[]{ time, turn, forward, alpha }; }
	private static float[] k( float time, float turn, float forward, float alpha, float lead ){ return new float[]{ time, turn, forward, alpha, lead }; }
}
