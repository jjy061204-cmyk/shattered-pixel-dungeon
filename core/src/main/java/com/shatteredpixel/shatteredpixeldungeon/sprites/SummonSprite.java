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

	public static class Slime extends SummonSprite { public Slime(){ super( "sprites/summons/slime.png", 16, 16 ); } }
	public static class BlueSlime extends SummonSprite { public BlueSlime(){ super( "sprites/summons/slime_blue.png", 16, 16 ); } }
	public static class RedSlime extends SummonSprite { public RedSlime(){ super( "sprites/summons/slime_red.png", 16, 16 ); } }
	public static class BlackSlime extends SummonSprite { public BlackSlime(){ super( "sprites/summons/slime_black.png", 16, 16 ); } }
	public static class Goblin extends SummonSprite { public Goblin(){ super( "sprites/summons/goblin.png", 16, 16 ); } }
	public static class EarthWisp extends SummonSprite { public EarthWisp(){ super( "sprites/summons/earth_wisp.png", 16, 16 ); } }
	public static class Fairy extends SummonSprite { public Fairy(){ super( "sprites/summons/fairy.png", 16, 16 ); } }
	public static class MudGolem extends SummonSprite { public MudGolem(){ super( "sprites/summons/mud_golem.png", 16, 16 ); } }
	public static class StoneGolem extends SummonSprite { public StoneGolem(){ super( "sprites/summons/stone_golem.png", 16, 16 ); } }
	public static class Kobold extends SummonSprite { public Kobold(){ super( "sprites/summons/kobold.png", 16, 16 ); } }
	public static class GoblinShaman extends SummonSprite { public GoblinShaman(){ super( "sprites/summons/goblin_shaman.png", 16, 16 ); } }
	public static class GrayWolf extends SummonSprite { public GrayWolf(){ super( "sprites/summons/gray_wolf.png", 16, 16 ); } }
	public static class SpikeTurtle extends SummonSprite { public SpikeTurtle(){ super( "sprites/summons/spike_turtle.png", 16, 16 ); } }
	public static class Lizardman extends SummonSprite { public Lizardman(){ super( "sprites/summons/lizardman.png", 16, 16 ); } }
	public static class RockGolem extends SummonSprite { public RockGolem(){ super( "sprites/summons/rock_golem.png", 16, 16 ); } }
	public static class Magitech extends SummonSprite { public Magitech(){ super( "sprites/summons/magitech.png", 16, 16 ); } }
	public static class ElfArcher extends SummonSprite { public ElfArcher(){ super( "sprites/summons/elf_archer.png", 16, 16 ); } }
	public static class OrcWarrior extends SummonSprite { public OrcWarrior(){ super( "sprites/summons/orc_warrior.png", 16, 16 ); } }
	public static class MonolithGolem extends SummonSprite { public MonolithGolem(){ super( "sprites/summons/monolith_golem.png", 20, 20 ); } }
	public static class Minotaur extends SummonSprite { public Minotaur(){ super( "sprites/summons/minotaur.png", 20, 20 ); } }
	public static class Harpy extends SummonSprite { public Harpy(){ super( "sprites/summons/harpy.png", 20, 20 ); } }
	public static class Siren extends SummonSprite { public Siren(){ super( "sprites/summons/siren.png", 20, 20 ); } }
	public static class Mermaid extends SummonSprite { public Mermaid(){ super( "sprites/summons/mermaid.png", 20, 20 ); } }
	public static class Astrea extends SummonSprite { public Astrea(){ super( "sprites/summons/legend_astrea.png", 20, 20 ); } }
	public static class Lunaris extends SummonSprite { public Lunaris(){ super( "sprites/summons/legend_lunaris.png", 20, 20 ); } }
	public static class Elysia extends SummonSprite { public Elysia(){ super( "sprites/summons/legend_elysia.png", 20, 20 ); } }
	public static class Garon extends SummonSprite { public Garon(){ super( "sprites/summons/legend_garon.png", 20, 20 ); } }
	public static class Silphina extends SummonSprite { public Silphina(){ super( "sprites/summons/legend_silphina.png", 20, 20 ); } }
}
