/*
 * Shattered Pixel Dungeon 모드: 현대 도시 영화관 관객
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ClerkSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//영화관 관객: 제자리에 앉아(서) 있고, 말을 걸면 한마디 함. 다치지 않음.
//look: 생김새 (0~3), seated: 상영관 의자에 앉은 관객이면 true (대사가 다름)
public class MovieGoer extends NPC {

	public int look = 0;
	public boolean seated = false;

	public MovieGoer(){
		super();
		updateSprite();
	}

	public MovieGoer( int look, boolean seated ){
		super();
		this.look = look;
		this.seated = seated;
		updateSprite();
	}

	private void updateSprite(){
		switch (look){
			case 0: default: spriteClass = ClerkSprite.GoerA.class; break;
			case 1: spriteClass = ClerkSprite.GoerB.class; break;
			case 2: spriteClass = ClerkSprite.GoerC.class; break;
			case 3: spriteClass = ClerkSprite.GoerD.class; break;
		}
	}

	@Override
	public String name() {
		return Messages.get( this, "name_" + look );
	}

	@Override
	public String description() {
		return Messages.get( this, "desc_" + look );
	}

	@Override
	protected boolean act() {
		//가만히 있음
		throwItems();
		spend( TICK );
		return true;
	}

	@Override
	public boolean interact( Char c ) {
		sprite.turnTo( pos, c.pos );
		if (c != Dungeon.hero) return true;
		String line = Messages.get( this, (seated ? "seat_" : "lobby_") + look + "_" + Random.Int( 3 ) );
		GLog.newLine();
		GLog.i( "%s: \"%s\"", Messages.titleCase( name() ), line );
		return true;
	}

	@Override
	public int defenseSkill( Char enemy ) {
		return INFINITE_EVASION;
	}

	@Override
	public void damage( int dmg, Object src ) {
		//다치지 않음
	}

	@Override
	public boolean add( Buff buff ) {
		return false;
	}

	@Override
	public boolean reset() {
		return true;
	}

	@Override
	protected Char chooseEnemy() {
		return null;
	}

	@Override
	public void beckon( int cell ) {
	}

	private static final String LOOK = "goer_look";
	private static final String SEATED = "goer_seated";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( LOOK, look );
		bundle.put( SEATED, seated );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		look = bundle.getInt( LOOK );
		seated = bundle.getBoolean( SEATED );
		updateSprite();
	}
}
