/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사의 소환수 그림 (sprites/summons/*.png, tools/art-src/summoner/make.py)
 *  칸 차례: 0-1 대기(깜빡임), 2-5 걷기, 6-8 공격(원거리·지원형은 같은 장으로 탄을 쏨), 9-12 쓰러짐, 13-18 평소 대기, 19-28 고유 대기 (idle.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonMob;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.watabou.noosa.TextureFilm;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

public abstract class SummonSprite extends MobSprite {

	//1~3성 그림은 뛰거나 물건을 던질 자리로 칸 둘레에 여백이 있음 (tools/art-src/summoner/idle.py): 좌우 3칸, 위 5칸
	public static final int PAD_X = 3, PAD_T = 5;
	private final int artW, artH;     //여백을 뺀 칸 크기

	public SummonSprite( String tex, int w, int h ){
		this( tex, w, h, true );
	}

	protected SummonSprite( String tex, int w, int h, boolean padded ){
		super();
		artW = w;
		artH = h;
		texture( tex );
		TextureFilm frames = padded ? new TextureFilm( texture, w + 2 * PAD_X, h + PAD_T ) : new TextureFilm( texture, w, h );
		if (padded){
			idle = new Animation( 6, true );
			idle.frames( frames, 13, 14, 15, 16, 17, 18 );
			special = new Animation( 8, false );
			special.frames( frames, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28 );
		} else {
			idle = new Animation( 2, true );
			idle.frames( frames, 0, 0, 0, 0, 0, 1 );
		}
		run = new Animation( 10, true );
		run.frames( frames, 2, 3, 4, 5 );
		attack = new Animation( 12, false );
		attack.frames( frames, 6, 7, 8, 0 );
		zap = attack.clone();
		die = new Animation( 10, false );
		die.frames( frames, 9, 10, 11, 12 );
		play( idle );
	}

	//───── 대기 ─────

	//고유 대기 동작: 가만히 있으면 가끔 (종마다 다름)
	protected Animation special;
	private float idleT = 0, nextSpecial = 4f + com.watabou.utils.Random.Float( 6f );
	private float still = 0;

	public void playSpecial(){
		if (special != null){ idleT = 0; play( special ); }
	}

	@Override
	public void update(){
		super.update();
		//원작 몹은 한 칸 옮긴 뒤에도 다음 행동까지 걷는 동작이 이어짐 → 소환수는 멈춰 서면 바로 대기 동작으로
		if (curAnim == run && !isMoving && ch != null){
			still += com.watabou.noosa.Game.elapsed;
			if (still > 0.12f) idle();
		} else {
			still = 0;
		}
		if (special != null && curAnim == idle && visible && (ch == null || ch.isAlive())){
			idleT += com.watabou.noosa.Game.elapsed;
			if (idleT >= nextSpecial){
				idleT = 0;
				nextSpecial = 7f + com.watabou.utils.Random.Float( 9f );
				play( special );
			}
		} else if (curAnim != special){
			idleT = 0;
		}
	}

	//고유기를 쓰는 모습 (따로 없으면 공격 동작). 공격과 달리 끝나도 실제 공격으로 이어지지 않음
	protected Animation castAnim;
	public void cast(){
		if (castAnim == null) castAnim = attack.clone();
		play( castAnim, true );
	}

	@Override
	public synchronized void onComplete( Animation anim ){
		if (anim != null && anim == special){
			idle();
			return;
		}
		if (animCallback == null && anim != null && (anim == castAnim || anim == zap)){
			idle();
			return;
		}
		super.onComplete( anim );
	}

	//5성 전설: 원작 영웅 도트를 바탕으로 한 20x20 16장 (원작 HeroSprite와 같은 차례 — 0-1 대기, 2-7 걷기, 8-12 쓰러짐, 13-15 공격)
	public static abstract class Legend extends SummonSprite {
		public Legend( String tex ){
			this( tex, 20 );
		}
		//size > 20: GPT 그림을 다듬은 48x48 정밀 도트(tools/art-src/summoner/gpt_legends/build.py) — 0.5배로 그려 원작 영웅과 같은 키
		public Legend( String tex, int size ){
			super( tex, size, size, false );
			TextureFilm frames = new TextureFilm( texture, size, size );
			if (size > 20){
				HeroSprite.smooth( texture, 0.5f );
				scale.set( 0.5f );
			}
			idle = new Animation( 1, true );
			idle.frames( frames, 0, 0, 0, 1, 0, 0, 1, 1 );
			run = new Animation( 20, true );
			run.frames( frames, 2, 3, 4, 5, 6, 7 );
			die = new Animation( 20, false );
			die.frames( frames, 8, 9, 10, 11, 12, 11 );
			attack = new Animation( 15, false );
			attack.frames( frames, 13, 14, 15, 0 );
			zap = attack.clone();
			//특별 대기 (정밀판 16~23장): 가만히 있으면 가끔 무기를 돌려 보거나 지팡이 끝을 빛냄
			if (size > 20 && texture.width >= size * 24){
				special = new Animation( 9, false );
				special.frames( frames, 16, 17, 18, 19, 20, 21, 22, 23 );
			}
			//평소 대기 (24~29장): 머리·망토가 날리고 검날·지팡이·후광이 빛남
			if (size > 20 && texture.width >= size * 30){
				idle = new Animation( 6, true );
				idle.frames( frames, 24, 25, 26, 27, 28, 29 );
			}
			play( idle );
		}
	}

	//5성의 던전 안 배율
	public static float legendScale( CharSprite s ){
		if (s instanceof Astrea || s instanceof Lunaris || s instanceof Elysia) return 0.5f;
		if (s instanceof Garon || s instanceof Silphina || s instanceof Barkan || s instanceof Kael || s instanceof Freya) return 0.4f;
		return 0;
	}

	//그림을 box 칸에 맞추는 배율 (4성 정밀판은 빈 둘레를 빼고 몸 크기로)
	public static float fit( CharSprite s, float box ){
		//5성은 던전에서의 배율 비율 그대로 — 그림마다 도트 촘촘함과 빈 둘레가 달라도 창에서 키가 같게 (20 = 5성이 차지하는 칸)
		float ds = legendScale( s );
		if (ds > 0){
			float r = box / 20f;
			if (r >= 2.5f) r = 2.5f * (float) Math.floor( r / 2.5f );   //크게 볼 때는 도트가 고르게 1배·1.25배로
			return ds * r;
		}
		if (s instanceof Epic){
			float k = Math.min( box / ((Epic) s).bodyW, box / ((Epic) s).bodyH );
			//굵은 도트(진화형 4성)를 작게 보일 때: 도트 한 칸이 화면에서 늘 같은 픽셀 수가 되게 맞춤 (일그러지지 않게)
			if (((Epic) s).drawScale >= 0.75f && k < 1f){
				float z = Math.max( 1f, com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.defaultZoom );
				k = Math.max( 1f, (float) Math.floor( k * z ) ) / z;
			}
			return k;
		}
		if (s instanceof SummonSprite) return Math.min( box / ((SummonSprite) s).artW, box / ((SummonSprite) s).artH );
		return Math.min( box / s.width, box / s.height );
	}

	//4성 정밀판 (진화형은 넷째 줄에 둘째 공격·시전 동작이 더 있음) (12-22 밤, tools/art-src/summoner/epic/build4.py): 12칸 x 3줄 = 36장, 0.375배로 그림 (키 25~31, 확대 8배에서 한 칸이 딱 3픽셀)
	//  0-5 대기, 6-13 걷기, 14-19 공격, 20-25 쓰러짐(빛이 되어 흩어짐), 26-35 특별 대기
	//  bodyW·bodyH = 가만히 있을 때 몸이 차지하는 칸 (칸 전체에는 휘두르는 무기 몫의 빈자리가 있음)
	public static abstract class Epic extends SummonSprite {
		public static final float SCALE = 0.375f;
		public final int bodyW, bodyH;
		public final float drawScale;

		public Epic( String tex, int w, int h, int bodyW, int bodyH ){
			this( tex, w, h, bodyW, bodyH, SCALE );
		}
		//5성 GPT 정밀판(tools/art-src/summoner/gpt_legends/native.py)은 0.4배 — 다른 5성과 같은 키
		public Epic( String tex, int w, int h, int bodyW, int bodyH, float drawScale ){
			super( tex, w, h, false );
			this.bodyW = bodyW; this.bodyH = bodyH; this.drawScale = drawScale;
			TextureFilm frames = new TextureFilm( texture, w, h );
			own = snap();
			HeroSprite.smooth( texture, own );
			scale.set( own );
			idle = new Animation( 6, true );
			idle.frames( frames, 0, 1, 2, 3, 4, 5 );
			run = new Animation( 16, true );
			run.frames( frames, 6, 7, 8, 9, 10, 11, 12, 13 );
			attack = new Animation( 16, false );
			attack.frames( frames, 14, 15, 16, 17, 18, 19 );
			zap = attack.clone();
			die = new Animation( 12, false );
			die.frames( frames, 20, 21, 22, 23, 24, 25 );
			special = new Animation( 9, false );
			special.frames( frames, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35 );
			//넷째 줄이 있으면: 36-41 둘째 근접 공격, 42-47 쏘거나 고유기를 쓰는 동작
			if (texture.height >= h * 4){
				strike = attack;
				strike2 = new Animation( 14, false );
				strike2.frames( frames, 36, 37, 38, 39, 40, 41 );
				zap = new Animation( 14, false );
				zap.frames( frames, 42, 43, 44, 45, 46, 47 );
				castAnim = new Animation( 11, false );
				castAnim.frames( frames, 42, 43, 44, 44, 45, 46, 47 );
			} else {
				//기존 4성: 기운을 모으는 동작(특별 대기 앞부분)에서 이어 내지름
				castAnim = new Animation( 16, false );
				castAnim.frames( frames, 27, 28, 29, 30, 31, 14, 15, 16, 17, 18, 19 );
			}
			play( idle );
		}
		private Animation strike, strike2;

		//근접 공격은 두 가지 동작을 섞어 씀 (무기로 치기 / 물기·박치기·몸통 등)
		@Override
		public synchronized void attack( int cell, Callback callback ){
			if (strike2 != null) attack = com.watabou.utils.Random.Int( 2 ) == 0 ? strike2 : strike;
			super.attack( cell, callback );
		}

		//굵은 도트(진화형 4성, 0.75배 이상)는 화면 확대에 맞춰 도트 한 칸이 늘 정수 픽셀이 되게 그림 (칸이 들쭉날쭉 일그러지지 않게)
		private float own;
		private float snap(){
			com.watabou.noosa.Camera cam = com.watabou.noosa.Camera.main;
			if (drawScale < 0.75f || cam == null || cam.zoom < 1f) return drawScale;
			return Math.max( 1f, (float) Math.floor( drawScale * cam.zoom + 0.4f ) ) / cam.zoom;
		}

		@Override
		public void update(){
			super.update();
			//확대를 바꾸면 다시 맞춤 (창 속 그림은 창이 정한 크기 그대로)
			if (ch != null && !isMoving && scale.x == own){
				float s = snap();
				if (s != own){
					own = s;
					scale.set( s );
					place( ch.pos );
				}
			}
		}
	}

	@Override
	protected boolean measured(){
		return true;
	}

	//칸 위쪽에 무기 몫의 여백이 있어서, 투사체·피·파편의 기준점을 몸 가운데로
	@Override
	public PointF center(){
		return bodyCenter();
	}

	@Override
	public void zap( int cell ){
		super.zap( cell );
		if (ch instanceof SummonMob && ((SummonMob) ch).ranged()){
			final SummonMob m = (SummonMob) ch;
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature sg = com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.of( m );
			if (sg != null){
				sg.shoot( this, cell, new Callback(){
					@Override
					public void call(){
						m.onZapComplete();
					}
				}, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.skilledShot( m, cell ) );
				Sample.INSTANCE.play( sg.lash || this instanceof Kael ? Assets.Sounds.MISS : this instanceof Silphina ? Assets.Sounds.ATK_SPIRITBOW : Assets.Sounds.ZAP );
				return;
			}
			MagicMissile.boltFromChar( parent, m.bolt, this, cell, new Callback(){
				@Override
				public void call(){
					m.onZapComplete();
				}
			} );
			Sample.INSTANCE.play( Assets.Sounds.ZAP );
		}
	}

	//1성 슬라임: 원작 슬라임 도트에 색만 바꿈 (tools/art-src/summoner/slimes.py) — 동작도 원작 SlimeSprite 그대로
	public static abstract class ClassicSlime extends SummonSprite {
		private final int blood;
		public ClassicSlime( String tex, int blood ){
			this( tex, blood, 14, 12 );
		}
		//2·3성 슬라임 (slimes2.py): 몸을 키우고 투구·수정·불꽃 등을 얹은 큰 칸, 동작 차례는 같음
		public ClassicSlime( String tex, int blood, int w, int h ){
			super( tex, w, h );
			this.blood = blood;
			//원래 8장(원작 슬라임 차례) + 8-13 평소 대기 + 14-23 고유 대기
			TextureFilm frames = new TextureFilm( texture, w + 2 * PAD_X, h + PAD_T );
			idle = new Animation( 5, true );
			idle.frames( frames, 8, 9, 10, 11, 12, 13 );
			special = new Animation( 9, false );
			special.frames( frames, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 );
			run = new Animation( 10, true );
			run.frames( frames, 0, 2, 3, 3, 2, 0 );
			attack = new Animation( 15, false );
			attack.frames( frames, 2, 3, 4, 6, 5 );
			zap = attack.clone();
			die = new Animation( 10, false );
			die.frames( frames, 0, 5, 6, 7 );
			play( idle );
		}
		@Override
		public int blood(){ return blood; }
	}

	public static class Slime extends ClassicSlime { public Slime(){ super( "sprites/summons/slime.png", 0xFF88CC44 ); } }
	public static class BlueSlime extends ClassicSlime { public BlueSlime(){ super( "sprites/summons/slime_blue.png", 0xFF4AA0F0 ); } }
	public static class RedSlime extends ClassicSlime { public RedSlime(){ super( "sprites/summons/slime_red.png", 0xFFF05030 ); } }
	public static class BlackSlime extends ClassicSlime { public BlackSlime(){ super( "sprites/summons/slime_black.png", 0xFF4A3A70 ); } }
	public static class Goblin extends SummonSprite { public Goblin(){ super( "sprites/summons/goblin.png", 16, 18 ); } }
	public static class EarthWisp extends SummonSprite { public EarthWisp(){ super( "sprites/summons/earth_wisp.png", 18, 16 ); } }
	public static class Fairy extends SummonSprite { public Fairy(){ super( "sprites/summons/fairy.png", 17, 18 ); } }
	public static class MudGolem extends SummonSprite { public MudGolem(){ super( "sprites/summons/mud_golem.png", 18, 16 ); } }
	public static class StoneGolem extends SummonSprite { public StoneGolem(){ super( "sprites/summons/stone_golem.png", 19, 16 ); } }
	public static class Kobold extends SummonSprite { public Kobold(){ super( "sprites/summons/kobold.png", 16, 18 ); } }
	public static class GoblinShaman extends SummonSprite { public GoblinShaman(){ super( "sprites/summons/goblin_shaman.png", 18, 18 ); } }
	public static class GrayWolf extends SummonSprite { public GrayWolf(){ super( "sprites/summons/gray_wolf.png", 18, 16 ); } }
	public static class SpikeTurtle extends SummonSprite { public SpikeTurtle(){ super( "sprites/summons/spike_turtle.png", 17, 16 ); } }
	public static class Lizardman extends SummonSprite { public Lizardman(){ super( "sprites/summons/lizardman.png", 19, 18 ); } }
	public static class RockGolem extends SummonSprite { public RockGolem(){ super( "sprites/summons/rock_golem.png", 19, 17 ); } }
	public static class Magitech extends SummonSprite { public Magitech(){ super( "sprites/summons/magitech.png", 17, 18 ); } }
	public static class ElfArcher extends SummonSprite { public ElfArcher(){ super( "sprites/summons/elf_archer.png", 17, 17 ); } }
	public static class OrcWarrior extends SummonSprite { public OrcWarrior(){ super( "sprites/summons/orc_warrior.png", 16, 18 ); } }
	public static class MonolithGolem extends Epic { public MonolithGolem(){ super( "sprites/summons/monolith_golem.png", 108, 70, 49, 57, 0.5f ); } }
	public static class Minotaur extends Epic { public Minotaur(){ super( "sprites/summons/minotaur.png", 94, 86, 74, 66 ); } }
	public static class Harpy extends Epic { public Harpy(){ super( "sprites/summons/harpy.png", 90, 74, 54, 63, 0.45f ); } }
	public static class Siren extends Epic { public Siren(){ super( "sprites/summons/siren.png", 106, 64, 44, 56, 0.45f ); } }
	public static class Mermaid extends Epic { public Mermaid(){ super( "sprites/summons/mermaid.png", 124, 68, 56, 61, 0.45f ); } }
	public static class Astrea extends Legend { public Astrea(){ super( "sprites/summons/legend_astrea.png", 48 ); } }
	public static class Lunaris extends Legend { public Lunaris(){ super( "sprites/summons/legend_lunaris.png", 48 ); } }
	public static class Elysia extends Legend { public Elysia(){ super( "sprites/summons/legend_elysia.png", 48 ); } }
	public static class Garon extends Epic { public Garon(){ super( "sprites/summons/legend_garon.png", 108, 65, 48, 46, 0.4f ); } }
	public static class Silphina extends Epic { public Silphina(){ super( "sprites/summons/legend_silphina.png", 98, 56, 43, 45, 0.4f ); } }

	public static class HornRabbit extends SummonSprite { public HornRabbit(){ super( "sprites/summons/horn_rabbit.png", 18, 17 ); } }
	public static class Mushling extends SummonSprite { public Mushling(){ super( "sprites/summons/mushling.png", 18, 16 ); } }
	public static class Firefly extends SummonSprite { public Firefly(){ super( "sprites/summons/firefly.png", 16, 16 ); } }
	public static class Sapling extends SummonSprite { public Sapling(){ super( "sprites/summons/sapling.png", 17, 18 ); } }
	public static class FrogKnight extends SummonSprite { public FrogKnight(){ super( "sprites/summons/frog_knight.png", 17, 16 ); } }
	public static class Cockatrice extends SummonSprite { public Cockatrice(){ super( "sprites/summons/cockatrice.png", 19, 19 ); } }
	public static class Centaur extends SummonSprite { public Centaur(){ super( "sprites/summons/centaur.png", 18, 18 ); } }
	public static class Salamander extends SummonSprite { public Salamander(){ super( "sprites/summons/salamander.png", 21, 16 ); } }
	public static class DarkElf extends SummonSprite { public DarkElf(){ super( "sprites/summons/dark_elf.png", 18, 17 ); } }
	public static class Griffin extends Epic { public Griffin(){ super( "sprites/summons/griffin.png", 116, 70, 53, 62, 0.5f ); } }
	public static class Unicorn extends Epic { public Unicorn(){ super( "sprites/summons/unicorn.png", 112, 72, 59, 60, 0.5f ); } }
	public static class Dullahan extends Epic { public Dullahan(){ super( "sprites/summons/dullahan.png", 116, 70, 61, 64, 0.5f ); } }
	public static class Barkan extends Epic { public Barkan(){ super( "sprites/summons/legend_barkan.png", 98, 58, 34, 49, 0.4f ); } }
	public static class Kael extends Epic { public Kael(){ super( "sprites/summons/legend_kael.png", 76, 60, 47, 49, 0.4f ); } }
	public static class Freya extends Epic { public Freya(){ super( "sprites/summons/legend_freya.png", 86, 69, 46, 58, 0.4f ); } }

	//12-23 진화형 41종. 4성은 굵은 손도트 (big1~4.py): 슬라임 1배, 나머지 0.75배
	public static class SlimeHeap extends ClassicSlime { public SlimeHeap(){ super( "sprites/summons/slime_heap.png", 0xFF88CC44, 20, 18 ); } }
	public static class HelmSlime extends ClassicSlime { public HelmSlime(){ super( "sprites/summons/slime_helm.png", 0xFF88CC44, 24, 25 ); } }
	public static class SlimeKing extends Epic { public SlimeKing(){ super( "sprites/summons/slime_king.png", 62, 41, 34, 29, 1f ); } }
	public static class FrostSlime extends ClassicSlime { public FrostSlime(){ super( "sprites/summons/slime_frost.png", 0xFF4AA0F0, 20, 18 ); } }
	public static class CrystalSlime extends ClassicSlime { public CrystalSlime(){ super( "sprites/summons/slime_crystal.png", 0xFF4AA0F0, 24, 24 ); } }
	public static class GlacierSlime extends Epic { public GlacierSlime(){ super( "sprites/summons/slime_glacier.png", 62, 45, 34, 33, 1f ); } }
	public static class FlameSlime extends ClassicSlime { public FlameSlime(){ super( "sprites/summons/slime_flame.png", 0xFFF05030, 20, 18 ); } }
	public static class LavaSlime extends ClassicSlime { public LavaSlime(){ super( "sprites/summons/slime_lava.png", 0xFFF05030, 24, 23 ); } }
	public static class VolcanoSlime extends Epic { public VolcanoSlime(){ super( "sprites/summons/slime_volcano.png", 62, 48, 34, 37, 1f ); } }
	public static class ShadowSlime extends ClassicSlime { public ShadowSlime(){ super( "sprites/summons/slime_shadow.png", 0xFF4A3A70, 20, 18 ); } }
	public static class VoidSlime extends ClassicSlime { public VoidSlime(){ super( "sprites/summons/slime_void.png", 0xFF4A3A70, 26, 23 ); } }
	public static class AbyssSlime extends Epic { public AbyssSlime(){ super( "sprites/summons/slime_abyss.png", 77, 48, 49, 34, 1f ); } }
	public static class GoblinWarlock extends SummonSprite { public GoblinWarlock(){ super( "sprites/summons/goblin_warlock.png", 20, 20 ); } }
	public static class GoblinKing extends Epic { public GoblinKing(){ super( "sprites/summons/goblin_king.png", 64, 41, 34, 40, 0.75f ); } }
	public static class RockSpirit extends SummonSprite { public RockSpirit(){ super( "sprites/summons/rock_spirit.png", 22, 18 ); } }
	public static class EarthSpirit extends SummonSprite { public EarthSpirit(){ super( "sprites/summons/earth_spirit.png", 21, 19 ); } }
	public static class EarthLord extends Epic { public EarthLord(){ super( "sprites/summons/earth_lord.png", 66, 51, 46, 48, 0.75f ); } }
	public static class FlowerFairy extends SummonSprite { public FlowerFairy(){ super( "sprites/summons/flower_fairy.png", 17, 18 ); } }
	public static class FairyPrincess extends SummonSprite { public FairyPrincess(){ super( "sprites/summons/fairy_princess.png", 22, 19 ); } }
	public static class FairyQueen extends Epic { public FairyQueen(){ super( "sprites/summons/fairy_queen.png", 61, 41, 39, 37, 0.75f ); } }
	public static class ThunderRabbit extends SummonSprite { public ThunderRabbit(){ super( "sprites/summons/thunder_rabbit.png", 19, 17 ); } }
	public static class WarRabbit extends SummonSprite { public WarRabbit(){ super( "sprites/summons/war_rabbit.png", 20, 20 ); } }
	public static class MoonRabbit extends Epic { public MoonRabbit(){ super( "sprites/summons/moon_rabbit.png", 52, 43, 40, 39, 0.75f ); } }
	public static class MushBrawler extends SummonSprite { public MushBrawler(){ super( "sprites/summons/mush_brawler.png", 20, 18 ); } }
	public static class MushKnight extends SummonSprite { public MushKnight(){ super( "sprites/summons/mush_knight.png", 21, 20 ); } }
	public static class MushLord extends Epic { public MushLord(){ super( "sprites/summons/mush_lord.png", 71, 43, 37, 42, 0.75f ); } }
	public static class LanternFly extends SummonSprite { public LanternFly(){ super( "sprites/summons/lantern_fly.png", 17, 17 ); } }
	public static class StarFly extends SummonSprite { public StarFly(){ super( "sprites/summons/star_fly.png", 22, 18 ); } }
	public static class AuroraFly extends Epic { public AuroraFly(){ super( "sprites/summons/aurora_fly.png", 51, 55, 41, 44, 0.75f ); } }
	public static class KoboldCaptain extends SummonSprite { public KoboldCaptain(){ super( "sprites/summons/kobold_captain.png", 21, 20 ); } }
	public static class DragonKobold extends Epic { public DragonKobold(){ super( "sprites/summons/dragon_kobold.png", 78, 43, 46, 42, 0.75f ); } }
	public static class SilverWolf extends SummonSprite { public SilverWolf(){ super( "sprites/summons/silver_wolf.png", 24, 17 ); } }
	public static class Fenrir extends Epic { public Fenrir(){ super( "sprites/summons/fenrir.png", 60, 38, 48, 34, 0.75f ); } }
	public static class IronTurtle extends SummonSprite { public IronTurtle(){ super( "sprites/summons/iron_turtle.png", 24, 16 ); } }
	public static class MountainTurtle extends Epic { public MountainTurtle(){ super( "sprites/summons/mountain_turtle.png", 68, 40, 52, 38, 0.75f ); } }
	public static class Treant extends SummonSprite { public Treant(){ super( "sprites/summons/treant.png", 24, 22 ); } }
	public static class ElderTreant extends Epic { public ElderTreant(){ super( "sprites/summons/elder_treant.png", 58, 48, 44, 48, 0.75f ); } }
	public static class FrogCommander extends SummonSprite { public FrogCommander(){ super( "sprites/summons/frog_commander.png", 20, 20 ); } }
	public static class FrogKing extends Epic { public FrogKing(){ super( "sprites/summons/frog_king.png", 75, 45, 41, 36, 0.75f ); } }
	public static class VenomCockatrice extends SummonSprite { public VenomCockatrice(){ super( "sprites/summons/venom_cockatrice.png", 25, 21 ); } }
	public static class Basilisk extends Epic { public Basilisk(){ super( "sprites/summons/basilisk.png", 52, 44, 40, 43, 0.75f ); } }
}
