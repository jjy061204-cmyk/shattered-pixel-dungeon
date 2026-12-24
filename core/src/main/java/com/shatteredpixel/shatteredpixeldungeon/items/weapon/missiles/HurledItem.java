/*
 * Shattered Pixel Dungeon 모드: 사냥꾼 투척수가 던진 물건 (12-25)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ThrowerBelt;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;

//투척 슬롯에 등록한 물건이 맞는 순간에만 잠깐 대신하는 투척 무기. 가방에 들어가거나 떨어지지 않음
// - 피해는 활 공격력의 2배(ThrowerBelt.MULT, 묵직한 투척으로 더함), 필요한 힘·거리 규칙은 활과 투척 무기 그대로
public class HurledItem extends MissileWeapon {

	private final Item src;

	{
		spawnedForEffect = true;
		sticky = false;
		hitSound = Assets.Sounds.HIT;
		levelKnown = cursedKnown = true;
		quantity = 1;
	}

	public HurledItem(){
		this( null );
	}

	public HurledItem( Item src ){
		this.src = src;
		if (src != null) image = src.image();
	}

	@Override
	public int defaultQuantity() {
		return 1;
	}

	@Override
	public int min( int lvl ) {
		return Math.round( ThrowerBelt.bow().min( lvl ) * ThrowerBelt.mult( src ) );
	}

	@Override
	public int max( int lvl ) {
		return Math.round( ThrowerBelt.bow().max( lvl ) * ThrowerBelt.mult( src ) );
	}

	@Override
	public int damageRoll( Char owner ) {
		return Math.max( 0, Math.round( ThrowerBelt.bow().damageRoll( owner ) * ThrowerBelt.mult( src ) ) );
	}

	@Override
	public int STRReq( int lvl ) {
		return ThrowerBelt.bow().STRReq();
	}

	@Override
	public void hitSound( float pitch ) {
		if (src instanceof Weapon) ((Weapon) src).hitSound( pitch );
		else super.hitSound( pitch );
	}
}
