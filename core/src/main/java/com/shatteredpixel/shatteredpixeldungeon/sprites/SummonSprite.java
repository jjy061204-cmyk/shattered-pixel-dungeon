/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사의 소환수 그림 (sprites/summons/*.png, tools/art-src/summoner/make.py)
 *  칸 차례: 0-1 대기(깜빡임), 2-5 걷기, 6-8 공격(원거리·지원형은 같은 장으로 탄을 쏨), 9-12 쓰러짐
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

public abstract class SummonSprite extends MobSprite {

	public SummonSprite( String tex, int w, int h ){
		super();
		texture( tex );
		TextureFilm frames = new TextureFilm( texture, w, h );
		idle = new Animation( 2, true );
		idle.frames( frames, 0, 0, 0, 0, 0, 1 );
		run = new Animation( 10, true );
		run.frames( frames, 2, 3, 4, 5 );
		attack = new Animation( 12, false );
		attack.frames( frames, 6, 7, 8, 0 );
		zap = attack.clone();
		die = new Animation( 10, false );
		die.frames( frames, 9, 10, 11, 12 );
		play( idle );
	}

	//5성 전설: 원작 영웅 도트를 바탕으로 한 20x20 16장 (원작 HeroSprite와 같은 차례 — 0-1 대기, 2-7 걷기, 8-12 쓰러짐, 13-15 공격)
	public static abstract class Legend extends SummonSprite {
		public Legend( String tex ){
			this( tex, 20 );
		}
		//size > 20: GPT 그림을 다듬은 48x48 정밀 도트(tools/art-src/summoner/gpt_legends/build.py) — 0.5배로 그려 원작 영웅과 같은 키
		public Legend( String tex, int size ){
			super( tex, size, size );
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
			play( idle );
		}

		public Animation special;
		private float idleT = 0, nextSpecial = 5f + com.watabou.utils.Random.Float( 6f );

		public void playSpecial(){
			if (special != null){ idleT = 0; play( special ); }
		}

		@Override
		public void update(){
			super.update();
			if (special != null && curAnim == idle && visible && (ch == null || ch.isAlive())){
				idleT += com.watabou.noosa.Game.elapsed;
				if (idleT >= nextSpecial){
					idleT = 0;
					nextSpecial = 7f + com.watabou.utils.Random.Float( 8f );
					play( special );
				}
			} else if (curAnim != special){
				idleT = 0;
			}
		}

		@Override
		public void onComplete( Animation anim ){
			if (anim == special){
				idle();
				return;
			}
			super.onComplete( anim );
		}
	}

	@Override
	public void zap( int cell ){
		super.zap( cell );
		if (ch instanceof SummonMob && ((SummonMob) ch).ranged()){
			final SummonMob m = (SummonMob) ch;
			MagicMissile.boltFromChar( parent, m.bolt, this, cell, new Callback(){
				@Override
				public void call(){
					m.onZapComplete();
				}
			} );
			Sample.INSTANCE.play( Assets.Sounds.ZAP );
		}
	}

	public static class Slime extends SummonSprite { public Slime(){ super( "sprites/summons/slime.png", 19, 16 ); } }
	public static class BlueSlime extends SummonSprite { public BlueSlime(){ super( "sprites/summons/slime_blue.png", 19, 16 ); } }
	public static class RedSlime extends SummonSprite { public RedSlime(){ super( "sprites/summons/slime_red.png", 19, 16 ); } }
	public static class BlackSlime extends SummonSprite { public BlackSlime(){ super( "sprites/summons/slime_black.png", 19, 16 ); } }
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
	public static class MonolithGolem extends SummonSprite { public MonolithGolem(){ super( "sprites/summons/monolith_golem.png", 27, 24 ); } }
	public static class Minotaur extends SummonSprite { public Minotaur(){ super( "sprites/summons/minotaur.png", 24, 24 ); } }
	public static class Harpy extends SummonSprite { public Harpy(){ super( "sprites/summons/harpy.png", 26, 24 ); } }
	public static class Siren extends SummonSprite { public Siren(){ super( "sprites/summons/siren.png", 24, 24 ); } }
	public static class Mermaid extends SummonSprite { public Mermaid(){ super( "sprites/summons/mermaid.png", 25, 24 ); } }
	public static class Astrea extends Legend { public Astrea(){ super( "sprites/summons/legend_astrea.png", 48 ); } }
	public static class Lunaris extends Legend { public Lunaris(){ super( "sprites/summons/legend_lunaris.png", 48 ); } }
	public static class Elysia extends Legend { public Elysia(){ super( "sprites/summons/legend_elysia.png", 48 ); } }
	public static class Garon extends Legend { public Garon(){ super( "sprites/summons/legend_garon.png", 48 ); } }
	public static class Silphina extends Legend { public Silphina(){ super( "sprites/summons/legend_silphina.png", 48 ); } }

	public static class HornRabbit extends SummonSprite { public HornRabbit(){ super( "sprites/summons/horn_rabbit.png", 18, 17 ); } }
	public static class Mushling extends SummonSprite { public Mushling(){ super( "sprites/summons/mushling.png", 18, 16 ); } }
	public static class Firefly extends SummonSprite { public Firefly(){ super( "sprites/summons/firefly.png", 16, 16 ); } }
	public static class Sapling extends SummonSprite { public Sapling(){ super( "sprites/summons/sapling.png", 17, 18 ); } }
	public static class FrogKnight extends SummonSprite { public FrogKnight(){ super( "sprites/summons/frog_knight.png", 17, 16 ); } }
	public static class Cockatrice extends SummonSprite { public Cockatrice(){ super( "sprites/summons/cockatrice.png", 19, 19 ); } }
	public static class Centaur extends SummonSprite { public Centaur(){ super( "sprites/summons/centaur.png", 18, 18 ); } }
	public static class Salamander extends SummonSprite { public Salamander(){ super( "sprites/summons/salamander.png", 21, 16 ); } }
	public static class DarkElf extends SummonSprite { public DarkElf(){ super( "sprites/summons/dark_elf.png", 18, 17 ); } }
	public static class Griffin extends SummonSprite { public Griffin(){ super( "sprites/summons/griffin.png", 27, 24 ); } }
	public static class Unicorn extends SummonSprite { public Unicorn(){ super( "sprites/summons/unicorn.png", 26, 24 ); } }
	public static class Dullahan extends SummonSprite { public Dullahan(){ super( "sprites/summons/dullahan.png", 25, 24 ); } }
	public static class Barkan extends Legend { public Barkan(){ super( "sprites/summons/legend_barkan.png", 48 ); } }
	public static class Kael extends Legend { public Kael(){ super( "sprites/summons/legend_kael.png", 48 ); } }
	public static class Freya extends Legend { public Freya(){ super( "sprites/summons/legend_freya.png", 48 ); } }
}
