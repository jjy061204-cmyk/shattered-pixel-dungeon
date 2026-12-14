/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 고룡의 둥지 몹 그림 (12-15 손도트로 새로 그림: tools/art-src/dragon/wyvern2.py·kin.py·whelp2.py)
 *  와이번 20x18 · 용인 무녀/사냥꾼 14x16 · 새끼 비룡 15x14(리퍼 악마와 같은 칸 배치) · 용골 망령 22x18
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.watabou.noosa.TextureFilm;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Callback;

public class DragonNestSprites {

	//용 숭배 무녀: 붉은 면사포·흰 예복의 용인, 불꽃 향로 지팡이
	public static class Priestess extends MobSprite {
		public Priestess(){
			super();
			texture( Assets.Sprites.DN_PRIESTESS );
			TextureFilm frames = new TextureFilm( texture, 14, 16 );

			idle = new Animation( 6, true );
			idle.frames( frames, 0, 0, 0, 1, 0, 0, 2, 2, 0, 1 );

			run = new Animation( 12, true );
			run.frames( frames, 3, 4, 5, 6, 7, 8 );

			attack = new Animation( 10, false );
			attack.frames( frames, 9, 10, 11, 10 );

			die = new Animation( 8, false );
			die.frames( frames, 12, 13, 14 );

			play( idle );
		}

		@Override
		public int blood() {
			return 0xFFE8D8B0;
		}
	}

	//와이번: 박쥐와 같은 칸 배치, 조금 크게
	public static class WyvernSprite extends MobSprite {

		private Animation inhale;
		private Emitter embers;

		public WyvernSprite(){
			super();
			texture( Assets.Sprites.DN_WYVERN );
			TextureFilm frames = new TextureFilm( texture, 20, 18 );

			idle = new Animation( 7, true );
			idle.frames( frames, 0, 1, 2, 1 );

			run = new Animation( 12, true );
			run.frames( frames, 0, 1, 2, 1 );

			attack = new Animation( 12, false );
			attack.frames( frames, 4, 5, 1 );

			inhale = new Animation( 8, true );
			inhale.frames( frames, 6, 7 );

			die = new Animation( 10, false );
			die.frames( frames, 8, 9, 10 );

			play( idle );
		}

		public void inhale(){
			play( inhale );
			if (embers == null && parent != null){
				embers = centerEmitter();
				embers.pour( FlameParticle.FACTORY, 0.08f );
			}
		}

		@Override
		public void play( Animation anim ) {
			if (anim != inhale && embers != null){
				embers.on = false;
				embers = null;
			}
			super.play( anim );
		}

		@Override
		public int blood() {
			return 0xFFE8D8B0;
		}
	}

	//용인 사냥꾼: 놀 주술사 첫 줄과 같은 칸 배치, 멀리서 불화살
	public static class Hunter extends MobSprite {

		private int cellToAttack;

		public Hunter(){
			super();
			texture( Assets.Sprites.DN_HUNTER );
			TextureFilm frames = new TextureFilm( texture, 14, 16 );

			idle = new Animation( 2, true );
			idle.frames( frames, 0, 0, 0, 1, 0, 0, 1, 1 );

			run = new Animation( 12, true );
			run.frames( frames, 2, 3, 4, 5 );

			attack = new Animation( 12, false );
			attack.frames( frames, 6, 7, 8 );

			zap = attack.clone();

			die = new Animation( 10, false );
			die.frames( frames, 9, 10, 11 );

			play( idle );
		}

		@Override
		public void attack( int cell ) {
			if (!Dungeon.level.adjacent( cell, ch.pos )) {
				cellToAttack = cell;
				zap( cell );
			} else {
				super.attack( cell );
			}
		}

		@Override
		public void onComplete( Animation anim ) {
			if (anim == zap) {
				idle();
				((MissileSprite) parent.recycle( MissileSprite.class )).
						reset( this, cellToAttack, new FireArrow(), new Callback() {
							@Override
							public void call() {
								ch.onAttackComplete();
							}
						} );
				Sample.INSTANCE.play( Assets.Sounds.ATK_SPIRITBOW, 1f, 0.9f );
			} else {
				super.onComplete( anim );
			}
		}

		public static class FireArrow extends Item {
			{
				image = ItemSpriteSheet.INCENDIARY_DART;
			}
		}
	}

	//새끼 비룡: 리퍼 악마와 같은 칸 배치, 조금 작게
	public static class WhelpSprite extends RipperSprite {
		public WhelpSprite(){
			super();
			//칸 좌표는 리퍼 그림(256x16) 기준 — dn_whelp.png도 256x16으로 맞춰 둠
			texture( Assets.Sprites.DN_WHELP );
		}

		@Override
		public int blood() {
			return 0xFFE8D8B0;
		}
	}

	//용골 망령: 리퍼 악마 칸 배치, 크게
	//용골 망령 (두 칸 몹): 머리 칸과 꼬리 칸을 따로 그림. 24x20, 칸보다 양옆 4px씩 넘쳐 등뼈가 이어짐
	public static class BoneDragonSprite extends MobSprite {
		public BoneDragonSprite(){
			super();
			texture( Assets.Sprites.DN_BONE_DRAGON );
			TextureFilm frames = new TextureFilm( texture, 24, 20 );

			idle = new Animation( 3, true );
			idle.frames( frames, 0, 0, 1, 0 );

			run = new Animation( 6, true );
			run.frames( frames, 2, 3, 4, 5 );

			attack = new Animation( 9, false );
			attack.frames( frames, 6, 7, 8 );

			die = new Animation( 8, false );
			die.frames( frames, 9, 10, 11, 12 );

			play( idle );
		}

		@Override
		public int blood() {
			return 0xFFCCCCCC;
		}
	}

	public static class BoneTailSprite extends MobSprite {
		public BoneTailSprite(){
			super();
			texture( Assets.Sprites.DN_BONE_TAIL );
			TextureFilm frames = new TextureFilm( texture, 24, 20 );

			idle = new Animation( 2, true );
			idle.frames( frames, 0, 0, 1, 1 );

			run = new Animation( 6, true );
			run.frames( frames, 2, 3, 4, 5 );

			attack = new Animation( 10, false );
			attack.frames( frames, 6, 7, 7, 8 );

			die = new Animation( 8, false );
			die.frames( frames, 9, 10, 11, 12 );

			play( idle );
		}

		//꼬리는 그림 왼쪽(꼬리 끝 쪽)으로 후려치므로, 공격할 때는 적을 등지게 돌림
		@Override
		public synchronized void attack( int cell, Callback callback ) {
			super.attack( cell, callback );
			if (ch != null && Dungeon.level != null
					&& cell % Dungeon.level.width() != ch.pos % Dungeon.level.width()) {
				flipHorizontal = !flipHorizontal;
			}
		}

		@Override
		public int blood() {
			return 0xFFCCCCCC;
		}
	}

	//알 둥지: 숨 쉬듯 빛나고 가끔 흔들림
	public static class EggNestSprite extends MobSprite {
		public EggNestSprite(){
			super();
			texture( Assets.Sprites.DN_EGG_NEST );

			perspectiveRaise = 5 / 16f;
			shadowWidth = 1f;
			shadowHeight = 0.4f;

			TextureFilm frames = new TextureFilm( texture, 16, 16 );

			idle = new Animation( 4, true );
			idle.frames( frames, 0, 0, 1, 2, 1, 0, 0, 0, 4, 5, 4, 0 );

			run = idle.clone();
			attack = idle.clone();

			die = new Animation( 8, false );
			die.frames( frames, 4, 5, 6, 7 );

			play( idle );
		}

		@Override
		public int blood() {
			return 0xFFFFE08A;
		}
	}
}
