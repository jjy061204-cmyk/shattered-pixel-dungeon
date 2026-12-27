/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 뿔: 붉은 고룡이 쓰러지며 하나 남기는 합성 재료 (장검·특대검·화염 폭발의 마법 막대 가운데 하나에)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AbyssTouch;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.AbyssFlood;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.Camera;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import java.util.ArrayList;

/*
 * 모드: 나락의 마법 막대 — 타락의 마법 막대 + 깊은 암흑의 뿌리 (items/Synthesis)
 *  떨어진 자리에서 폭발해 그 칸과 둘레 여덟 칸의 적 모두에게 타락의 판정을 똑같이 함 (피해는 없음, 빈 칸에 쏴도 폭발).
 *  타락시키는 힘이 두 배에 가깝고, 버텨 낸 적은 뿌리에 묶인 채 나락의 손길(AbyssTouch)이 쌓여 다음 폭발에 더 쉽게 타락함.
 *  타락한 적은 공격이 세지고 3분의 1의 빠르기로 스러지며, 폭발에 휘말린 타락한 아군은 체력을 회복함 (12-28 강화, 사용자 요청)
 */
public class WandOfAbyss extends WandOfCorruption {

	public static final float ROOT = 3f, MEND = 0.25f;

	{
		image = ItemSpriteSheet.WAND_ABYSS;

		//겨눈 칸에서 멈춰 폭발함 (빈 칸을 겨눠 여럿을 한꺼번에 휘말리게 할 수 있음)
		collisionProperties = Ballistica.PROJECTILE;
	}

	@Override
	protected float power( int lvl ) {
		return 6 + lvl*0.6f;
	}

	@Override
	protected float power( Mob enemy ) {
		return super.power( enemy ) * AbyssTouch.power( enemy );
	}

	@Override
	protected void onCorrupted( Mob enemy ) {
		Corruption c = enemy.buff( Corruption.class );
		if (c != null) c.deep = true;
	}

	//더 걸 것이 없는 적(이미 파멸이나 타락에 빠진 적)에게는 걸려 있는 디버프를 모두 연장함. 처음 거는 시간의 세 배까지 (마비는 처음 시간으로 되돌리기만)
	@Override
	@SuppressWarnings("unchecked")
	protected boolean exhausted( Mob enemy ) {
		float add = 6 + buffedLvl()*3;
		boolean any = false;
		for (Buff b : enemy.buffs()){
			if (!(b instanceof FlavourBuff) || !inflicts( b )) continue;
			float more = Math.min( add, (b instanceof Paralysis ? 1 : 3)*add - b.cooldown() );
			if (more <= 0) continue;
			Buff.affect( enemy, (Class<? extends FlavourBuff>) b.getClass(), more );
			any = true;
		}
		if (any && enemy.sprite != null && enemy.sprite.visible) enemy.sprite.showStatus( 0xC060FF, Messages.get( this, "prolonged" ) );
		return any;
	}

	@Override
	public void onZap( Ballistica bolt ) {
		int cell = bolt.collisionPos;

		//아홉 칸을 칸 모양 그대로 채우며 넘쳐흐르는 타락의 입자
		AbyssFlood.burst( cell );
		Camera.main.shake( 1, 0.2f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.6f, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.7f, 0.7f );

		//맞은 칸에 있는 것은 타락의 마법 막대처럼 가리지 않고, 둘레는 적에게만
		ArrayList<Char> hit = EastArm.around( curUser, cell );
		Char main = Actor.findChar( cell );
		if (main instanceof Mob && !thrall( main )) hit.add( 0, main );
		else if (main == null) Dungeon.level.pressCell( cell );

		for (Char ch : hit){
			if (!(ch instanceof Mob) || !ch.isAlive()) continue;
			corrupt( (Mob) ch );
			if (ch.isAlive() && ch.alignment == Char.Alignment.ENEMY){
				Buff.prolong( ch, Roots.class, ROOT );
				AbyssTouch.stack( ch );
			}
			wandProc( ch, chargesPerCast() );
		}

		//휘말린 타락한 아군은 나락의 힘으로 되살아남
		for (int i : PathFinder.NEIGHBOURS9){
			Char ch = Actor.findChar( cell + i );
			if (thrall( ch ) && !hit.contains( ch )) mend( ch );
		}
	}

	//타락해 영웅을 따르는 몹
	private static boolean thrall( Char ch ){
		return ch instanceof Mob && ch.isAlive() && ch.alignment == Char.Alignment.ALLY && ch.buff( Corruption.class ) != null;
	}

	private static void mend( Char ch ){
		int heal = Math.min( ch.HT - ch.HP, Math.max( 1, Math.round( ch.HT * MEND ) ) );
		if (heal <= 0) return;
		ch.HP += heal;
		if (ch.sprite != null && ch.sprite.visible) ch.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
	}

	@Override
	public void staffFx( MagesStaff.StaffParticle particle ) {
		super.staffFx( particle );
		if (Random.Int( 4 ) == 0) particle.color( 0xE02858 );
	}
}
