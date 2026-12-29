/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Preparation;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndChooseSubclass;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;

import java.util.ArrayList;

public class TengusMask extends Item {
	
	private static final String AC_WEAR	= "WEAR";
	
	{
		stackable = false;
		image = ItemSpriteSheet.MASK;

		defaultAction = AC_WEAR;

		unique = true;
	}
	
	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_WEAR );
		return actions;
	}
	
	@Override
	public void execute( Hero hero, String action ) {

		super.execute( hero, action );

		if (action.equals( AC_WEAR )) {
			
			curUser = hero;

			//모드: 마도사는 가면으로도 학파를 고름 (개발자 상자·뒤집힌 던전)
			if (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isMagus( hero )){
				if (hero.subClass == HeroSubClass.NONE) GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndSchools( this, hero ) );
				return;
			}
			GameScene.show( new WndChooseSubclass( this, hero ) );
			
		}
	}
	
	@Override
	public boolean doPickUp(Hero hero, int pos) {
		Badges.validateMastery();
		return super.doPickUp( hero, pos );
	}
	
	@Override
	public boolean isUpgradable() {
		return false;
	}
	
	@Override
	public boolean isIdentified() {
		return true;
	}
	
	public void choose( HeroSubClass way ) {
		
		detach( curUser.belongings.backpack );
		Catalog.countUse( getClass() );
		
		curUser.spend( Actor.TICK );
		curUser.busy();
		
		curUser.subClass = way;
		Talent.initSubclassTalents(curUser);
		grant( curUser, way );
		
		curUser.sprite.operate( curUser.pos );
		Sample.INSTANCE.play( Assets.Sounds.MASTERY );
		
		Emitter e = curUser.sprite.centerEmitter();
		e.pos(e.x-2, e.y-6, 4, 4);
		e.start(Speck.factory(Speck.MASK), 0.05f, 20);
		GLog.p( Messages.get(this, "used"));
		//모드: 사냥꾼의 영혼의 활에 새로운 힘이 깃듦 (변형은 활 아이템 창에서 고름)
		com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow.hint( curUser );
		
	}

	//모드: 특수 전직의 자격 — 기사단장·마도사 (12-29)
	@Override
	public String desc(){ return super.desc() + com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Awakening.hint( Dungeon.hero ); }

	@Override
	public com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite.Glowing glowing(){
		return com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Awakening.open( Dungeon.hero ) ? new com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite.Glowing( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Awakening.GOLD, 0.8f ) : null;
	}

	//모드: 전직하며 받는 버프와 아이템 (테스터 리모컨의 전직 변경도 여기를 거침)
	public static void grant( Hero curUser, HeroSubClass way ){
		//검술이 바뀌면 퀵슬롯에 넣어 둔 예전 검술의 기술은 빠짐
		SkillSlot.sweep( curUser );
		if (way == HeroSubClass.ASSASSIN && curUser.invisible > 0){
			Buff.affect(curUser, Preparation.class);
		}
		//모드: 마법 기사의 전직
		if (way == HeroSubClass.STARLIGHT_KNIGHT){
			Buff.affect(curUser, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.StarEther.class).gain(0);
		}
		if (way == HeroSubClass.FORM_KNIGHT){
			Buff.affect(curUser, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FormQuick.class).refreshButton();
		}
		//모드: 테이머의 전직 (탐험가는 탐험가의 도구가방을 받음)
		if (way == HeroSubClass.COMMANDER){
			com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff.affect( curUser, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CommandOrders.class );
		}
		//모드: 운명의 딜러는 행운 칩(뽑기 버튼)과 전직 기념 칩을 받음
		if (way == HeroSubClass.FATE_DEALER){
			Buff.affect(curUser, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips.class).welcome();
			com.shatteredpixel.shatteredpixeldungeon.items.bags.GearCase.grant( curUser );
		}
		//모드: 하이 롤러는 슬롯머신 버튼과 전직 기념 플래티넘 칩
		if (way == HeroSubClass.HIGH_ROLLER){
			Buff.affect(curUser, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HighRollerSlots.class).welcome();
		}
		//모드: 마스터의 전직 — 칩 슈터는 칩 케이스와 칩 10개, 극한의 승부사는 밑천 칩 20개
		if (way == HeroSubClass.CHIP_SHOOTER){
			ChipCase.grant( curUser );
		}
		if (way == HeroSubClass.EDGE_GAMBLER){
			Buff.affect(curUser, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips.class)
					.gain( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.EDGE_CHIPS );
		}
		//모드: 사냥꾼 투척수는 투척 슬롯 버튼
		if (way == HeroSubClass.THROWER){
			Buff.affect(curUser, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ThrowerBelt.class).refreshButton();
		}
		//모드: 도적 자객은 기름 추출 세트
		if (way == HeroSubClass.CUTTHROAT){
			OilKit.grant( curUser );
		}
		//모드: 마법사 막대 장인은 세공 도구
		if (way == HeroSubClass.WANDWRIGHT){
			com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit.grant( curUser );
		}
		if (way == HeroSubClass.FLYING_BLADE){
			Buff.affect(curUser, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlyingClay.class).refreshButton();
		}
	}
}
