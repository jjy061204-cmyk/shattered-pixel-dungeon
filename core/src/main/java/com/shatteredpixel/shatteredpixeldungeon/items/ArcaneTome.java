/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사의 고유 아이템 '마도서' (12-25): 손에 드는 마법 촉매. 강화할수록 모든 마법이 강해짐
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageBattle;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndMageSpells;

import java.util.ArrayList;

public class ArcaneTome extends MeleeWeapon {

	public static final String AC_CAST = "CAST";

	{
		image = ItemSpriteSheet.ARCANE_TOME;
		hitSound = Assets.Sounds.HIT_MAGIC;
		hitSoundPitch = 0.9f;
		tier = 1;
		unique = true;
		bones = false;
		defaultAction = AC_CAST;
	}

	public static ArcaneTome equipped( Hero hero ){
		if (hero == null || hero.belongings == null) return null;
		if (hero.belongings.weapon() instanceof ArcaneTome) return (ArcaneTome) hero.belongings.weapon();
		return null;
	}

	public static ArcaneTome held( Hero hero ){
		return hero == null || hero.belongings == null ? null : hero.belongings.getItem( ArcaneTome.class );
	}

	//무기로서는 약함. 배틀메이지가 들면 마력 칼날이 섬
	@Override
	public int min( int lvl ){ return MageBattle.is( Dungeon.hero ) ? MageBattle.tomeMin( lvl ) : 1 + lvl; }

	@Override
	public int max( int lvl ){ return MageBattle.is( Dungeon.hero ) ? MageBattle.tomeMax( lvl ) : 6 + 2 * lvl; }

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_DROP );
		actions.remove( AC_THROW );
		actions.add( AC_CAST );
		return actions;
	}

	@Override
	public String defaultAction(){ return AC_CAST; }

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_CAST )){
			if (Mana.of( hero ) == null) GLog.i( Messages.get( this, "not_magus" ) );
			else GameScene.show( new WndMageSpells( this, hero, false ) );
		}
	}

	//겨누는 중에 마도서 칸을 누르면 그 적에게 바로 발사 (QuickSlotButton이 조준 칸을 물어봄)
	@Override
	public int targetingPos( Hero user, int dst ){
		return MageCast.aimPos( user, dst );
	}

	@Override
	public String desc(){
		String d = Messages.get( this, "desc" );
		Hero h = Dungeon.hero;
		Mana m = Mana.of( h );
		if (m == null) return d;
		int l = buffedLvl();
		d += "\n\n" + Messages.get( this, "mana", m.current(), m.max() );
		d += "\n\n" + Messages.get( this, "power", MageSpell.MISSILE.min( l ), MageSpell.MISSILE.max( l ), MageSpell.SLASH.min( l ), MageSpell.SLASH.max( l ) );
		School s = School.of( h );
		d += "\n\n" + (s == null ? Messages.get( this, "no_school" ) : Messages.get( this, s == School.GRAND ? "grand" : "school", s.sub.title() ));
		return d;
	}

	//퀵슬롯 숫자는 지금 마나
	@Override
	public String status(){
		Mana m = Mana.of( Dungeon.hero );
		return m == null ? null : Integer.toString( m.current() );
	}

	@Override
	public Item random(){ return this; }

	@Override
	public int value(){ return 0; }
}
